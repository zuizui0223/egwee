#!/usr/bin/env python3
"""CM03A schema and source metadata, no numeric ecological outcomes."""
import argparse, hashlib, io, json
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.parse import urlparse
import openpyxl
R=4969330
API=f"https://zenodo.org/api/records/{R}"
FILE="Koski et al. 2018_Data_ProcRoySoc.xlsx"
MD5="2d26307743e8a22384781854b8f2f33b"
def read(u,cap=4000000):
    p=urlparse(u)
    if p.scheme!="https" or p.netloc!="zenodo.org" or not (u==API or u.startswith(API+"/files/") or u.startswith(f"https://zenodo.org/records/{R}/files/")):raise ValueError("unexpected source URL")
    with urlopen(Request(u,headers={"User-Agent":"EGWEE-CM03A-source-audit"}),timeout=24) as r:b=r.read(cap+1)
    if len(b)>cap:raise ValueError("oversize")
    return b
def load_source():
    m=json.loads(read(API))
    assert m["id"]==R
    entries=[f for f in m["files"] if f["key"]==FILE]
    assert len(entries)==1
    f=entries[0]
    assert f["checksum"]=="md5:"+MD5
    b=read(f["links"].get("self") or f["links"]["content"])
    assert len(b)==f["size"] and hashlib.md5(b).hexdigest()==MD5
    return b,m
def main():
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    try:
        b,m=load_source()
        w=openpyxl.load_workbook(io.BytesIO(b),read_only=True,data_only=True)
        sheets=[]
        for s in w:
            item={"sheet":s.title,"rows":s.max_row,"cols":s.max_column}
            if s.title.strip().casefold()=="metadata":
                # Only source-defined documentation worksheet; not analytic data.
                item["codebook"]=[[str(x)[:300] if x is not None else None for x in row] for row in list(s.values)[:160]]
            else:
                it=iter(s.values)
                item["header_first_rows"]=[ [str(x)[:150] if isinstance(x,str) else None if x is None else "<NUM>" for x in next(it)] ]
            sheets.append(item)
        out={"status":"CM03A_SCHEMA_ONLY_COMPLETE","record_id":R,"title":m["metadata"]["title"],"bytes":len(b),"md5":MD5,"sha256":hashlib.sha256(b).hexdigest(),"sheets":sheets,"effect_estimated":False}
    except Exception as e:out={"status":"CM03A_STOP","reason":type(e).__name__+": "+str(e)[:200],"effect_estimated":False}
    a.output.write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
    print(json.dumps(out,sort_keys=True),flush=True)
    return 0 if out["status"]=="CM03A_SCHEMA_ONLY_COMPLETE" else 1
if __name__=="__main__":raise SystemExit(main())
