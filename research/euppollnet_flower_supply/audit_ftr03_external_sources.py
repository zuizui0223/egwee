#!/usr/bin/env python3
"""Original metadata and one official anonymous archive attempt; no effects."""
import json,io,hashlib,urllib.parse,urllib.request,urllib.error
from openpyxl import load_workbook
from run_ftr01_trait_allocation import download
def api(url):return json.loads(download(url,limit=10_000_000))
def dryad():
    base="https://datadryad.org"
    d=api(base+"/api/v2/datasets/"+urllib.parse.quote("doi:10.5061/dryad.8cz8w9gm1",safe=""))
    v=api(urllib.parse.urljoin(base,d["_links"]["stash:version"]["href"]))
    f=api(urllib.parse.urljoin(base,v["_links"]["stash:files"]["href"]))["_embedded"]["stash:files"]
    out=[]
    for r in f:
        a={"name":r.get("path") or r.get("name"),"size":r.get("size"),"published_digest":r.get("digest"),"digest_type":r.get("digestType")}
        try:
            url=urllib.parse.urljoin(base,r["_links"]["stash:download"]["href"]);b=download(url)
            a["sha256"]=hashlib.sha256(b).hexdigest()
            assert r.get("digestType")!="sha-256" or a["sha256"]==r["digest"]
            w=load_workbook(io.BytesIO(b),read_only=True,data_only=True)
            a["sheets"]=[{"sheet":s.title,"rows":s.max_row,"columns":s.max_column,"header":[str(x)[:80] if x is not None else None for x in next(s.values)]} for s in w];w.close()
            a["status"]="ACQUIRED_SCHEMA_ONLY"
        except Exception as ex:a.update(status="SOURCE_STOP",error_type=type(ex).__name__,http_status=getattr(ex,"code",None))
        out.append(a)
    return {"status":"INVENTORY_ONLY","files":out}
def mendeley():
    a=api("https://data.mendeley.com/public-api/datasets/3jv3h7c3bh/files?version=1")
    if isinstance(a,dict):a=a.get("files",[])
    return {"status":"INVENTORY_ONLY","files":[{"name":f.get("filename") or f.get("name"),"id":f.get("id"),"size":f.get("size")} for f in a]}
if __name__=="__main__":
    o={}
    for n,f in (("chacoff",dryad),("keasar",mendeley)):
        try:o[n]=f()
        except Exception as ex:o[n]={"status":"SOURCE_STOP","error_type":type(ex).__name__,"http_status":getattr(ex,"code",None)}
    with open("ftr03_inventory.json","w") as f:json.dump(o,f,indent=2)
    print("FTR03_INVENTORY "+json.dumps(o,sort_keys=True),flush=True)
