#!/usr/bin/env python3
"""GR02 official source inventory; never fit ecology or emit original values."""
import argparse, csv, hashlib, io, json, re, urllib.request, urllib.error, urllib.parse, zipfile
from pathlib import PurePosixPath
from openpyxl import load_workbook

MAX=100*1024*1024
HOSTS=("zenodo.org","figshare.com","envidat.ch","wsl.ch","datadryad.org","amazonaws.com","s3.eu-central-1.amazonaws.com","figshareusercontent.com")
def get(url):
    u=urllib.parse.urlparse(url)
    if u.scheme!="https" or not any(u.hostname==h or u.hostname.endswith("."+h) for h in HOSTS):
        raise ValueError("UNREVIEWED_HOST")
    req=urllib.request.Request(url,headers={"User-Agent":"EGWEE-GR02-source-inventory/1.0"})
    with urllib.request.urlopen(req,timeout=45) as r:
        b=r.read(MAX+1)
        if len(b)>MAX: raise ValueError("SIZE_STOP")
        return b
def api(url): return json.loads(get(url))
def digest(b): return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"md5":hashlib.md5(b).hexdigest()}
# Only field labels with identifiable schema semantics, never arbitrary cell values.
def header(h):
    h=[str(v).strip() if v is not None else "" for v in h]
    keys=[]
    for v in h:
        if len(v)<=80 and re.fullmatch(r"[A-Za-z0-9_ .()/:%-]+",v or "") and re.search(r"site|plot|garden|location|habitat|date|year|month|day|time|duration|effort|minute|hour|round|season|transect|survey|census|sample|plant|flower|pollin|insect|visit|taxon|species|family|order|genus|abundan|count|frequency|seed|fruit|treat|obser|network|interaction|individual|replic|block|unit|^id$|^id_|^n$|^bee|^fly|^syrph",v,re.I):
            keys.append(v)
    return {"columns":len(h),"semantic_headers":keys[:100]}
def tab(name,b):
    if name.lower().endswith(".xlsx"):
        w=load_workbook(io.BytesIO(b),read_only=True,data_only=True)
        out=[]
        for s in w:
            # Read first row only, shape from worksheet metadata; never dump cells.
            h=next(s.iter_rows(min_row=1,max_row=1,values_only=True),())
            out.append({"sheet":s.title,"declared_rows_including_header":s.max_row,"declared_columns":s.max_column,**header(h)})
        w.close()
        return {"sheets":out}
    if name.lower().endswith((".csv",".tsv",".txt")):
        if name.lower().endswith(".txt"): return {"format":"text_not_inspected"}
        for enc in ("utf-8-sig","cp1252","latin-1"):
            try: txt=b.decode(enc); break
            except UnicodeDecodeError: pass
        sep="\t" if name.lower().endswith(".tsv") else None
        if sep is None:
            try: sep=csv.Sniffer().sniff(txt[:8192],delimiters=",;\t").delimiter
            except csv.Error: sep=","
        reader=csv.reader(io.StringIO(txt,newline=""),delimiter=sep)
        h=next(reader,[])
        n=0; ragged=0
        for row in reader:
            n+=1;ragged+=len(row)!=len(h)
        return {"rows_excluding_header":n,"ragged_rows":ragged,**header(h)}
    return {"format":"not_parsed"}
def inspect(name,b):
    out={"name":name,**digest(b)}
    if name.lower().endswith(".zip"):
        with zipfile.ZipFile(io.BytesIO(b)) as z:
            fs=[x for x in z.infolist() if not x.is_dir() and "__MACOSX" not in x.filename and not PurePosixPath(x.filename).name.startswith(".")]
            out["archive_member_count"]=len(fs)
            out["members"]=[]
            for f in fs[:200]:
                item={"name":f.filename,"uncompressed_bytes":f.file_size}
                if f.file_size<=MAX and f.filename.lower().endswith((".xlsx",".csv",".tsv")) and not re.search(r"(^|/)(03_site_data|07_pollination_success)/",f.filename):
                    try: item.update(tab(f.filename,z.read(f)))
                    except Exception as ex: item["schema_error"]=type(ex).__name__
                out["members"].append(item)
            out["member_listing_truncated"]=len(fs)>200
    else:
        out.update(tab(name,b))
    return out
def download(name,url,md5=None):
    try:
        b=get(url)
        if md5 and hashlib.md5(b).hexdigest().lower()!=md5.lower(): return {"name":name,"status":"DIGEST_STOP",**digest(b)}
        return {"status":"ACQUIRED_SCHEMA_ONLY","publisher_md5_verified":bool(md5),**inspect(name,b)}
    except urllib.error.HTTPError as ex: return {"name":name,"status":"ACCESS_STOP","http_status":ex.code}
    except Exception as ex: return {"name":name,"status":"ACCESS_OR_FORMAT_STOP","error_type":type(ex).__name__}
def dryad(doi):
    q=urllib.parse.quote("doi:"+doi,safe="")
    d=api("https://datadryad.org/api/v2/datasets/"+q)
    href=d["_links"]["stash:version"]["href"]
    v=api(urllib.parse.urljoin("https://datadryad.org",href))
    fs=api(urllib.parse.urljoin("https://datadryad.org",v["_links"]["stash:files"]["href"]))
    files=fs.get("_embedded",{}).get("stash:files",[])
    out={"published_file_count":len(files),"version":v.get("versionNumber"),"inventory":[]}
    for f in files:
        name=f.get("path") or f.get("name")
        item={"name":name,"bytes":f.get("size"),"digest":f.get("digest"),"digest_type":f.get("digestType")}
        # one official anonymous access attempt per small original structured source, only GERMANY.
        if doi.endswith("9s4mw6mxm") and name and name.lower().endswith((".csv",".xlsx",".zip")):
            link=f.get("_links",{}).get("stash:download",{}).get("href")
            if link: item["acquisition"]=download(name,urllib.parse.urljoin("https://datadryad.org",link))
        out["inventory"].append(item)
    return out
def run(s):
    if s=="IBERIA":
        return {"files":[download("Sup_CODE_Resubmission.zip","https://zenodo.org/records/17362189/files/Sup_CODE_Resubmission.zip?download=1","7243776b1fd8f2b9340321be5e7a4185")]}
    if s=="MENORCA":
        a=api("https://api.figshare.com/v2/articles/21213587")
        return {"version":a.get("version"),"doi":a.get("doi"),"files":[download(f["name"],f["downloadUrl"],f.get("computed_md5")) for f in a["files"]]}
    if s=="ZURICH":
        return {"files":[download("RejiChacko_etal_2025_EnviDat.zip","https://www.envidat.ch/dataset/d8e61f31-c2e5-4052-8784-b1624dfbfc40/resource/cef4a88c-0ef6-4327-a4a0-fc7d33b468e5/download/rejichacko_etal_2025_envidat.zip")]}
    if s=="GERMANY": return dryad("10.5061/dryad.9s4mw6mxm")
    if s=="SCHWARZ": return dryad("10.5061/dryad.qz612jmbp")
    raise ValueError("UNKNOWN")
def main():
    p=argparse.ArgumentParser();p.add_argument("source",choices=["IBERIA","MENORCA","ZURICH","GERMANY","SCHWARZ"]);a=p.parse_args()
    out={"source":a.source,"stage":"SOURCE_INVENTORY_ONLY","effect_estimated":False,"model_admission":False,"raw_rows_redistributed":False}
    try: out.update(run(a.source))
    except urllib.error.HTTPError as ex: out.update(status="METADATA_ACCESS_STOP",http_status=ex.code)
    except Exception as ex: out.update(status="METADATA_OR_FORMAT_STOP",error_type=type(ex).__name__)
    if "status" not in out: out["status"]="INVENTORY_RETURNED_NOT_MODEL_ADMISSION"
    t=json.dumps(out,sort_keys=True)
    open("gr02_"+a.source+".json","w").write(t+"\n")
    print("GR02_RESULT "+t,flush=True)
if __name__=="__main__":main()
