#!/usr/bin/env python3
"""GR02B header/codebook and key-only audit; no biological outcome estimates."""
import argparse, csv, io, json, hashlib, re, urllib.request, urllib.parse, zipfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from openpyxl import load_workbook
from audit_gr02_original_sources import get
COMMIT="31716d21d5aad8c27c1d91dd0620149ef42e8836"
RAW="https://raw.githubusercontent.com/joseblanuza/EuPPollNet/"+COMMIT+"/"
ZIP="https://www.envidat.ch/dataset/d8e61f31-c2e5-4052-8784-b1624dfbfc40/resource/cef4a88c-0ef6-4327-a4a0-fc7d33b468e5/download/rejichacko_etal_2025_envidat.zip"
SHA="b1ea0dc54d0c6e33bfacb44d7285377ec3e113807cc945fc2dfbfcc3e534bcc9"
def fetch(url,n=None):
    req=urllib.request.Request(url,headers={"User-Agent":"EGWEE-GR02B/1.0"})
    with urllib.request.urlopen(req,timeout=35) as r: return r.read(n) if n else r.read()
def norm(v): return re.sub(r"[^a-z0-9]","",str(v).lower())
def header(path):
    try:
        raw=fetch(RAW+urllib.parse.quote(path,safe="/"),32768)
        h=next(csv.reader(io.StringIO(raw.decode("latin1"),newline="")))
        # Only literal header fields; count rather than emit potential values from malformed tables.
        ns=[norm(x) for x in h]
        return {"path":path,"status":"HEADER_READ","columns":len(h),
                "explicit_effort":any(re.search(r"effort|duration|samplingminutes|observationminutes|observedminutes|^minutes$|^minute$|^min$|^durationmin$",x) for x in ns),
                "time":any(re.search(r"^date$|^day$|^month$|^year$|date|time|round|^hour$|^start$|^end$",x) for x in ns),
                "site":any(re.search(r"site|locality|plot|transect|location|network",x) for x in ns),
                "plant":any(re.search(r"plant|flower",x) for x in ns)}
    except Exception as ex: return {"path":path,"status":"HEADER_STOP","error_type":type(ex).__name__}
def process_script(path):
    try:
        s=fetch(RAW+urllib.parse.quote(path,safe="/")).decode("utf-8",errors="replace")
        return {"path":path,"status":"CODE_READ","effort_token":bool(re.search(r"sampling_effort_minutes",s,re.I)),
                "effort_or_duration_token":bool(re.search(r"effort|duration",s,re.I))}
    except Exception as ex: return {"path":path,"status":"CODE_STOP","error_type":type(ex).__name__}
def eu():
    url="https://api.github.com/repos/joseblanuza/EuPPollNet/git/trees/"+COMMIT+"?recursive=1"
    t=json.loads(fetch(url))
    if t.get("truncated"): raise ValueError("TRUNCATED_TREE")
    paths=[x["path"] for x in t["tree"] if x["type"]=="blob"]
    files=[p for p in paths if re.fullmatch(r"Data/1_Raw_data/[^/]+/(Interaction_data|Flower_count)\.csv",p,re.I)]
    scripts=[p for p in paths if re.fullmatch(r"Scripts/1_Processing_networks/\d+_.*\.R",p)]
    assert len(files)==70 and len({p.split("/")[2] for p in files})==40
    with ThreadPoolExecutor(max_workers=8) as e:
        h=list(e.map(header,sorted(files))); r=list(e.map(process_script,sorted(scripts)))
    out={}
    for kind in ("interaction_data","flower_count"):
        a=[x for x in h if kind in x["path"].lower().split("/")[-1]]
        out[kind]={"files":len(a),"read":sum(x["status"]=="HEADER_READ" for x in a),"effort_fields":sum(x.get("explicit_effort",False) for x in a),"time_fields":sum(x.get("time",False) for x in a),"site_fields":sum(x.get("site",False) for x in a),"plant_fields":sum(x.get("plant",False) for x in a)}
    return {"raw_file_counts":out,"original_directories":40,"scripts":len(r),"scripts_read":sum(x["status"]=="CODE_READ" for x in r),"explicit_effort_token_scripts":sum(x.get("effort_token",False) for x in r),"effort_or_duration_token_scripts":sum(x.get("effort_or_duration_token",False) for x in r),"headers":h,"processing_scripts":r}
def zurich():
    b=get(ZIP); assert hashlib.sha256(b).hexdigest()==SHA
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        cb=load_workbook(io.BytesIO(z.read("01_metadata/data_description.xlsx")),read_only=True,data_only=True)
        notes={}
        for sheet in ["05_raw_sampling_data","06_individual_traits","06_species_temporal_flower_visi"]:
            # Source codebook descriptions only, limit matrix to identifier descriptions.
            s=cb[sheet]; rr=list(s.values)
            if sheet=="06_species_temporal_flower_visi": rr=rr[:6]
            notes[sheet]=[[str(v)[:350] if v is not None else None for v in row] for row in rr]
        cb.close()
        w=load_workbook(io.BytesIO(z.read("05_field_data/raw_sampling_data.xlsx")),read_only=True,data_only=True)
        rr=iter(w["raw_sampling_data"].values); h=list(next(rr)); rows=list(rr); w.close()
        if "Id" not in h: raise ValueError("RAW_ID_SCHEMA_STOP")
        def valid(v): return v is not None and str(v).strip().lower() not in ("","na","nan","none")
        rawids={str(row[h.index("Id")]).strip() for row in rows if valid(row[h.index("Id")])}
        out={"raw_header":[str(v) for v in h],"raw_rows":len(rows),"raw_id_count":len(rawids),"raw_missing_id_rows":sum(not valid(row[h.index("Id")]) for row in rows),"codebook":notes}
        for kind,name in [("trait","06_trait_data/individual_traits.csv"),("matrix","06_trait_data/species_temporal_flower_visitation_matrix.csv")]:
            reader=csv.DictReader(io.StringIO(z.read(name).decode("utf-8-sig"),newline="")); rows=list(reader)
            assert "Id" in reader.fieldnames
            ids={str(row["Id"]).strip() for row in rows if valid(row["Id"])}
            key=["Id","capture_date","phytometer_plant"]
            keys={tuple(str(row[k]).strip() for k in key) for row in rows if all(valid(row[k]) for k in key)}
            out[kind]={"headers":reader.fieldnames if kind=="trait" else reader.fieldnames[:4],"rows":len(rows),"id_count":len(ids),"ids_intersection_with_raw":len(ids&rawids),"ids_not_in_raw":len(ids-rawids),"unique_id_date_plant_keys":len(keys),"missing_key_rows":sum(not all(valid(row[k]) for k in key) for row in rows)}
        return out
def main():
    p=argparse.ArgumentParser();p.add_argument("source",choices=["EU","ZURICH"]);a=p.parse_args()
    out={"source":a.source,"status":"SOURCE_GRAIN_AUDIT_ONLY","effect_estimated":False,"model_admission":False}
    try: out.update(eu() if a.source=="EU" else zurich())
    except Exception as ex: out.update(status="SOURCE_STOP",error_type=type(ex).__name__)
    with open("gr02b_"+a.source+".json","w") as f: json.dump(out,f,indent=2,sort_keys=True)
    # Limit public logs to summary and codebook; full header/code token registry in aggregate artifact.
    safe={k:v for k,v in out.items() if k not in ("headers","processing_scripts")}
    print("GR02B_RESULT "+json.dumps(safe,sort_keys=True),flush=True)
if __name__=="__main__":main()
