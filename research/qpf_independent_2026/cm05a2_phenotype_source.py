#!/usr/bin/env python3
"""CM05A2: institutional-catalogue-linked Zenodo mirror, schema-only."""
import argparse,hashlib,io,json,re
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.parse import urlparse
from collections import Counter
import openpyxl
from cm03a_pollen_source import load_source as pollen_source
R=4068919
API=f"https://zenodo.org/api/records/{R}"
F="Koskietal_EvoLett_PhenotypicData_DriftLoad_InbreedingDepression.xlsx"
def read(u,cap=8_000_000):
    p=urlparse(u)
    if p.scheme!="https" or p.hostname!="zenodo.org" or not (u==API or u.startswith(API+"/files/") or u.startswith(f"https://zenodo.org/records/{R}/files/")):raise ValueError("unexpected source URL")
    with urlopen(Request(u,headers={"User-Agent":"EGWEE-CM05A2-source-audit"}),timeout=25) as r:b=r.read(cap+1)
    if len(b)>cap:raise ValueError("size cap")
    return b
def load():
    m=json.loads(read(API))
    assert m["id"]==R and "selfing ability and drift load evolve with range expansion" in m["metadata"]["title"].casefold()
    f=[f for f in m["files"] if f["key"]==F];assert len(f)==1
    f=f[0];b=read(f["links"].get("self") or f["links"]["content"])
    assert len(b)==f["size"] and f["checksum"]=="md5:"+hashlib.md5(b).hexdigest()
    return b,m,f
def norm(x):return re.sub(r"[^a-z0-9]","",str(x).casefold())
def main():
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    try:
        b,m,f=load()
        pb,_=pollen_source();assert hashlib.sha256(pb).hexdigest()=="b81b77248b75330049e1ddd8ae026db127f838e979620a0415a5addb9a7e8f27"
        pw=openpyxl.load_workbook(io.BytesIO(pb),read_only=True,data_only=True);it=iter(pw["PopVis Rates_ PL_Depletion"].values);assert next(it)[0]=="Population"
        ref={norm(row[0]) for row in it if row[0] is not None};assert len(ref)==23
        w=openpyxl.load_workbook(io.BytesIO(b),read_only=True,data_only=True)
        out={"status":"CM05A2_SCHEMA_COMPLETE","record_id":R,"title":m["metadata"]["title"],"doi":m.get("doi"),"file":F,"size":len(b),"md5":f["checksum"],"sha256":hashlib.sha256(b).hexdigest(),"sheets":[],"effect_computed":False}
        for s in w:
            assert s.max_row*s.max_column<2_000_000
            rr=[r for r in s.values if any(x is not None for x in r)]
            h=rr[0]
            d={"sheet":s.title,"nonempty_data_rows":len(rr)-1,"headers":[str(x)[:200] if x is not None else None for x in h]}
            if "description" in s.title.casefold() or "metadata" in s.title.casefold():
                d["codebook"]=[[str(x)[:300] if x is not None else None for x in row] for row in rr[:100]]
            else:
                for j,x in enumerate(h):
                    if norm(x) in {"pop","population","popid","populationid","momp","mompop","matpop","maternalpop","populationname","populationcode"}:
                        keys={norm(r[j]) for r in rr[1:] if r[j] is not None}
                        d.setdefault("population_key_checks",[]).append({"column":str(x),"unique":len(keys),"overlap":len(keys&ref),"source_only":len(keys-ref),"pollen_only":len(ref-keys)})
            out["sheets"].append(d)
    except Exception as e:out={"status":"CM05A2_SOURCE_STOP","reason":type(e).__name__+": "+str(e)[:200],"effect_computed":False}
    a.output.write_text(json.dumps(out,indent=2,sort_keys=True)+"\n");print(json.dumps(out,sort_keys=True),flush=True)
    return 0 if out["status"]=="CM05A2_SCHEMA_COMPLETE" else 1
if __name__=="__main__":raise SystemExit(main())
