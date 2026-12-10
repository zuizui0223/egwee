#!/usr/bin/env python3
"""CM04A schema only: original mating-system archive, no biological outcomes."""
import argparse,csv,hashlib,io,json,re,zipfile
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.parse import urlparse
from collections import Counter
import openpyxl
from cm03a_pollen_source import load_source as pollen_source
R=4994886
API=f"https://zenodo.org/api/records/{R}"
MAX=8_000_000
EXT={".xlsx",".csv",".tsv",".txt",".r",".docx"}
KEYS={"pop","population","popid","populationid","popname","populationname"}
def read(u):
    p=urlparse(u)
    if p.scheme!="https" or p.netloc!="zenodo.org" or not (u==API or u.startswith(API+"/files/") or u.startswith(f"https://zenodo.org/records/{R}/files/")):raise ValueError("unexpected URL")
    with urlopen(Request(u,headers={"User-Agent":"EGWEE-CM04A-source-audit"}),timeout=22) as r:b=r.read(MAX+1)
    if len(b)>MAX:raise ValueError("size cap")
    return b
def source():
    m=json.loads(read(API));assert m["id"]==R
    return m
def raw(f):
    b=read(f["links"].get("self") or f["links"]["content"])
    assert len(b)==f["size"] and f["checksum"]=="md5:"+hashlib.md5(b).hexdigest()
    return b
def norm(s):return re.sub(r"[^a-z0-9]","",str(s).casefold())
def rows_schema(header,rows,reference):
    h=[str(x)[:120] if x is not None else None for x in header]
    d={"headers":h,"nonempty_rows":len(rows),"column_types":[dict(Counter(type(row[j]).__name__ if j<len(row) else "absent" for row in rows)) for j in range(len(h))]}
    for j,k in enumerate(h):
        if norm(k) in KEYS:
            v=[str(r[j]).strip() for r in rows if j<len(r) and r[j] is not None and str(r[j]).strip()]
            d.setdefault("population_key_audit",[]).append({"column":k,"nonempty":len(v),"unique":len(set(v)),"exact_overlap_with_CM03":len(set(v)&reference),"reference_unique":len(reference)})
    return d
def schema(name,b,reference):
    ext=Path(name).suffix.lower()
    if ext==".xlsx":
        w=openpyxl.load_workbook(io.BytesIO(b),read_only=True,data_only=True);out=[]
        for s in w:
            if s.max_row*s.max_column>1_000_000:raise ValueError("sheet extent cap")
            it=iter(s.values);h=next(it);rr=[r for r in it if any(x is not None for x in r)]
            item={"sheet":s.title,"rows":s.max_row,"cols":s.max_column,**rows_schema(h,rr,reference)}
            if norm(s.title) in {"metadata","codebook","columnheaderdescriptions","readme"}:
                item["codebook"]=[[str(x)[:240] if x is not None else None for x in row] for row in rr[:100]]
            out.append(item)
        return {"sheets":out}
    if ext in {".csv",".tsv",".txt"}:
        s=b.decode("utf-8-sig")
        if "readme" in name.casefold():return {"codebook":s[:5000]}
        try:d=csv.Sniffer().sniff(s[:3000],delimiters=",\t;")
        except csv.Error:return {"line_count":len(s.splitlines()),"structured_header_unverified":True}
        it=csv.reader(io.StringIO(s),d);h=next(it);rr=[r for r in it if any(x.strip() for x in r)]
        return rows_schema(h,rr,reference)
    if ext==".r":return {"line_count":len(b.splitlines()),"code_only":True}
    if ext==".docx":return {"word_document_bytes_verified":True,"not_parsed":True}
    return {}
def main():
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    out={"status":"CM04A_SCHEMA_ONLY_COMPLETE","outcome_computed":False,"raw_rows_exported":False,"files":[]}
    try:
        pb,_=pollen_source();assert hashlib.sha256(pb).hexdigest()=="b81b77248b75330049e1ddd8ae026db127f838e979620a0415a5addb9a7e8f27"
        pw=openpyxl.load_workbook(io.BytesIO(pb),read_only=True,data_only=True);it=iter(pw["PopVis Rates_ PL_Depletion"].values);h=next(it);assert h[0]=="Population"
        ref={str(row[0]).strip() for row in it if row[0] is not None};assert len(ref)==23
        m=source();out.update(title=m["metadata"]["title"],record_id=R,doi=m.get("doi"))
        assert "outcrossing rate" in m["metadata"]["title"].casefold()
        fs=m["files"];assert len(fs)<=40
        eligible=[f for f in fs if Path(f["key"]).suffix.lower() in EXT and 0<f["size"]<=MAX];assert len(eligible)<=20
        for f in fs:
            z={k:f.get(k) for k in ("key","size","checksum")}
            if f in eligible:
                try:
                    b=raw(f);z.update(status="SCHEMA_READ",sha256=hashlib.sha256(b).hexdigest(),schema=schema(f["key"],b,ref))
                except Exception as e:z.update(status="ACCESS_OR_SCHEMA_STOP",reason=type(e).__name__+": "+str(e)[:160])
            else:z["status"]="NOT_IN_BOUNDED_SCOPE"
            out["files"].append(z)
    except Exception as e:out.update(status="CM04A_STOP",reason=type(e).__name__+": "+str(e)[:160])
    a.output.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n");print(json.dumps(out,sort_keys=True),flush=True)
    return 0 if out["status"]=="CM04A_SCHEMA_ONLY_COMPLETE" else 1
if __name__=="__main__":raise SystemExit(main())
