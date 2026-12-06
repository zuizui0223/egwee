#!/usr/bin/env python3
"""RICH01 source-only audit, frozen before reading linked outcomes.
Published Ecology 2024 DOI 10.1002/ecy.4331, deposited version
10.6084/m9.figshare.23808870.v1. Retrieve original bytes, verify advertised
size and MD5 when provided, record SHA256, inventory supported table formats,
and count literal candidate key overlaps with source-pinned ECH02 seedlings.
No guessed crosswalks, coordinate matching, phenotype associations, fitted
models, raw records, site labels, or individual identifiers exported.
A candidate overlap is not an authorized linkage until source semantics,
grain, cohort and endpoint conventions are established. Do not change ECH02A-C.
"""
import csv, hashlib, io, json, re, zipfile
from collections import Counter, defaultdict
from pathlib import Path
from urllib.error import HTTPError
from audit_echinacea_author_semantics import official_drum, pinned, rows
from audit_echinacea_longterm_sources import get, js, safe_name, CAP
from audit_ech02_focal_circle_join import HASHES, c, integer, missing

DOI="10.6084/m9.figshare.23808870.v1"
FIG="https://api.figshare.com/v2/articles/23808870/versions/1"
ROOT=Path(__file__).resolve().parents[2]
IDPAT=re.compile(r"(?:^id$|id$|sling|seedl|tag|focal|mother|maternal|individual|plant|circle|record|^code$)",re.I)
COVPAT=re.compile(r"dist|maternal|density|size|height|leaf|leav|rosette|diam|age|year|cohort|alive|dead|surviv|status|flower|stage|repro|ld|^n$|count|leaf|neighbor|neighbour|site|pop|focal|sling|id|tag",re.I)
def norm(s):
    return re.sub(r"[^a-z0-9]","",str(s).lower())
def valid(v):
    return v is not None and str(v).strip().lower() not in ("","na","nan","null","none","<na>")
def stringify(v):
    return str(v).strip() if valid(v) else ""
def safe_headers(h):
    return [str(x)[:100] if re.fullmatch(r"[A-Za-z0-9_. /()%-]{0,100}",str(x)) else "<nonstandard_header>" for x in h]
def schema(name,df,old):
    df.columns=[str(x).strip() for x in df.columns]
    if len(set(df.columns))!=len(df.columns):return {"table":name,"status":"duplicate_headers"}
    cols=list(df.columns)
    out={"table":name,"status":"table_inspected","rows":len(df),"columns":safe_headers(cols),
         "nonmissing_counts":{},"candidate_keys":[],"numeric_covariates":[]}
    # Every displayed quantity is an aggregate, never individual values.
    data={}
    for k in cols:
        if not re.fullmatch(r"[A-Za-z0-9_. /()%-]{1,100}",k):continue
        if not COVPAT.search(k) and not IDPAT.search(k):continue
        v=[stringify(x) for x in df[k].tolist()]
        data[k]=v;nn=sum(bool(x) for x in v)
        out["nonmissing_counts"][k]=nn
        if COVPAT.search(k):
            def isnum(a):
                try:return float(a)==float(a) and abs(float(a))!=float("inf")
                except (ValueError,TypeError):return False
            out["numeric_covariates"].append({"field":k,"numeric_rows":sum(isnum(x) for x in v if x),"nonmissing_rows":nn})
    for k,v in data.items():
        if not IDPAT.search(k):continue
        ids=set(x for x in v if x)
        # Only exact, case-sensitive key comparisons; do not coerce
        # numerical-looking identifiers or join using row order.
        for label,ref in old.items():
            common=ids & ref
            if not common and norm(k)!=norm(label):continue
            ct=Counter(x for x in v if x)
            out["candidate_keys"].append({"field":k,"legacy_field":label,
                "new_distinct":len(ids),"legacy_distinct":len(ref),
                "exact_overlap":len(common),"new_only":len(ids-ref),
                "legacy_only":len(ref-ids),"matched_rows":sum(ct[x] for x in common),
                "matched_keys_with_repeated_rows":sum(ct[x]>1 for x in common),
                "semantic_linkage_confirmed":False})
    return out

def load_table(name,raw):
    import pandas as pd
    ext=name.lower().rsplit(".",1)[-1]
    if ext in ("csv","tsv"):
        return [(name,pd.read_csv(io.BytesIO(raw),sep="\t" if ext=="tsv" else ",",dtype=str,keep_default_na=False,encoding="utf-8-sig"))]
    if ext=="xlsx":
        return [(name+"::"+safe_name(k),d) for k,d in pd.read_excel(io.BytesIO(raw),sheet_name=None,dtype=str).items()]
    if ext in ("rds","rdata","rda"):
        import pyreadr,tempfile
        with tempfile.NamedTemporaryFile(suffix="."+ext) as f:
            f.write(raw);f.flush()
            res=pyreadr.read_r(f.name)
            return [(name+"::"+safe_name(str(k)),d) for k,d in res.items()]
    return []

def documentation(name,raw):
    t=raw.decode("utf-8-sig",errors="replace")
    # Report symbolic field/read-operation names, not literal examples,
    # source-code strings, sensitive location values, or raw rows.
    terms=sorted(set(re.findall(r"\b[A-Za-z][A-Za-z0-9_.]{0,80}\b",t)))
    terms=[x for x in terms if COVPAT.search(x) and not re.search(r"latitude|longitude|coordinates|GPS",x,re.I)]
    ops=sorted(set(re.findall(r"\b(?:read\.csv|read_csv|read\.table|readRDS|load|merge|left_join|inner_join|filter|subset|mutate|reshape|pivot_longer|aster)\b",t)))
    # Only safe identifier-like terms that contain recognizable semantic
    # vocabulary; no digit-bearing codes from prose or examples.
    return {"document":name,"symbolic_terms":[x for x in terms if not re.search(r"\d",x)][:180],"operations":ops}

def inspect(name,raw,old,receipt,depth=0):
    digest=hashlib.sha256(raw).hexdigest()
    receipt["inspected_files"].append({"name":name,"bytes":len(raw),"sha256":digest})
    if zipfile.is_zipfile(io.BytesIO(raw)):
        if depth>1:raise ValueError("nested archive depth")
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            members=[x for x in z.infolist() if not x.is_dir()]
            if len(members)>200 or sum(x.file_size for x in members)>CAP*3:raise ValueError("archive cap")
            for f in members:
                n=safe_name(f.filename)
                if f.file_size>CAP:raise ValueError("member cap")
                inspect(name+"::"+n,z.read(f),old,receipt,depth+1)
        return
    ext=name.lower().rsplit(".",1)[-1]
    if ext in ("csv","tsv","xlsx","rds","rdata","rda"):
        try:
            tables=load_table(name,raw)
            if not tables:receipt["unsupported_tables"].append({"name":name,"reason":"no_readable_data_frame"})
            for n,d in tables:receipt["tables"].append(schema(n,d,old))
        except Exception as e:receipt["unsupported_tables"].append({"name":name,"reason":type(e).__name__})
    elif ext in ("r","rmd","txt","md","qmd"):
        receipt["documents"].append(documentation(name,raw))

def run():
    d={"status":"SOURCE_AUDIT_PENDING","doi":DOI,"raw_records_exported":False,
       "model_fitted":False,"same_seedling_linkage_confirmed":False,
       "inspected_files":[],"tables":[],"documents":[],"unsupported_tables":[],"downloads":[]}
    try:
        m=js(FIG)
        if m.get("id")!=23808870 or m.get("doi")!=DOI:raise ValueError("version DOI mismatch")
        d["source_title"]=m.get("title")
        d["license"]=(m.get("license") or {}).get("name")
        f=official_drum("11299/227155")
        oldm=rows(pinned(f,"mating_potential.csv",HASHES["mating_potential.csv"]))
        olds=rows(pinned(f,"seedling_demography.csv",HASHES["seedling_demography.csv"]))
        circles={c(r["focalCd"]) for r in oldm}
        linked=[r for r in olds if c(r["focalCd"]) in circles]
        old={"slingCd":{c(r["slingCd"]) for r in linked if not missing(r["slingCd"])},
             "focalCd":{c(r["focalCd"]) for r in linked if not missing(r["focalCd"])}}
        if len(old["slingCd"])!=914 or len(old["focalCd"])!=306:raise ValueError("legacy pinned denominator changed")
        d["legacy_linked_seedlings"]=len(old["slingCd"]);d["legacy_positive_circles"]=len(old["focalCd"])
        files=m.get("files",[])
        if not files:raise ValueError("no original files")
        for f in files:
            name=safe_name(f["name"]);entry={"name":name,"file_id":f.get("id"),"declared_bytes":f.get("size")}
            d["downloads"].append(entry)
            try:
                if not 0<f["size"]<=CAP:raise ValueError("size cap")
                raw,_=get(f["download_url"])
                if len(raw)!=f["size"]:raise ValueError("declared size mismatch")
                md5=f.get("computed_md5") or f.get("supplied_md5")
                if md5 and hashlib.md5(raw).hexdigest()!=md5:raise ValueError("MD5 mismatch")
                entry.update(status="download_verified",md5_verified=bool(md5),sha256=hashlib.sha256(raw).hexdigest())
                inspect(name,raw,old,d)
            except Exception as e:
                entry.update(status="source_stop",error=type(e).__name__)
                if isinstance(e,HTTPError):entry["http_status"]=e.code
        d["status"]="RICH01_SOURCE_AUDIT_COMPLETE" if all(x.get("status")=="download_verified" for x in d["downloads"]) else "RICH01_PARTIAL_SOURCE_STOP"
    except Exception as e:
        d.update(status="RICH01_SOURCE_STOP",error=type(e).__name__)
        if isinstance(e,HTTPError):d["http_status"]=e.code
    return d
if __name__=="__main__":
    d=run()
    p=ROOT/"source_receipt/rich01.json";p.parent.mkdir(exist_ok=True)
    p.write_text(json.dumps(d,indent=2)+"\n")
    print(json.dumps(d,indent=2))
