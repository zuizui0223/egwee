#!/usr/bin/env python3
"""SC01A: official source schema only, no effect values."""
import argparse, csv, hashlib, io, json, re, zipfile
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.error import HTTPError
from urllib.parse import urlparse,urljoin,quote
from xml.etree import ElementTree as ET

BASE="https://media.springernature.com/original/springer-static/esm/art%3A10.1038%2Fs41437-021-00463-4/MediaObjects/"
FILES=["41437_2021_463_MOESM1_ESM.docx","41437_2021_463_MOESM3_ESM.docx"]
API="https://datadryad.org/api/v2/datasets/"+quote("doi:10.5061/dryad.pvmcvdnmb",safe="")
HOSTS={"media.springernature.com","datadryad.org"}
MAX=8_000_000
NS={"w":"http://schemas.openxmlformats.org/wordprocessingml/2006/main"}

def read(url):
    if urlparse(url).scheme!="https" or urlparse(url).hostname not in HOSTS:
        raise ValueError("unexpected source host")
    with urlopen(Request(url,headers={"User-Agent":"EGWEE-SC01A-source-audit/2026-12-10"}),timeout=22) as r:
        b=r.read(MAX+1)
    if len(b)>MAX:raise ValueError("oversize source")
    return b

def text(cell):return " ".join(t.text or "" for t in cell.findall(".//w:t",NS)).strip()

def schema(b):
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        root=ET.fromstring(z.read("word/document.xml"))
    tabs=[]
    for tab in root.findall(".//w:tbl",NS):
        rr=tab.findall("w:tr",NS)
        if not rr:continue
        cells=[r.findall("w:tc",NS) for r in rr]
        # Headers are inspection only. Numeric cells omitted; not reading effect estimates.
        labels=[]
        for c in cells[0]:
            t=text(c);labels.append(re.sub(r"\b\d+(?:[.,]\d+)?%?\b","<NUM>",t)[:200])
        tabs.append({"rows":len(rr),"column_count_range":[min(map(len,cells)),max(map(len,cells))],"first_header_row":labels})
    return {"tables":tabs,"table_count":len(tabs)}

def fail(e):return {"status":"ACCESS_OR_SCHEMA_STOP","type":type(e).__name__,"reason":str(e)[:150]}
def main():
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    out={"status":"SC01A_SCHEMA_AUDIT_COMPLETE","supplements":{},"dryad":{},"outcomes_computed":False,"raw_rows_exported":False}
    for name in FILES:
        try:
            b=read(BASE+name)
            out["supplements"][name]={"status":"SCHEMA_READ","bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),**schema(b)}
        except Exception as e:out["supplements"][name]=fail(e)
    try:
        meta=json.loads(read(API))
        assert meta.get("identifier")=="doi:10.5061/dryad.pvmcvdnmb"
        v=meta.get("_links",{}).get("stash:version",{}).get("href")
        if not v:raise ValueError("official version link missing")
        ver=json.loads(read(urljoin(API,v)))
        f=ver.get("_links",{}).get("stash:files",{}).get("href")
        if not f:raise ValueError("official file list link missing")
        manifest=json.loads(read(urljoin(API,f)))
        entries=manifest.get("_embedded",{}).get("stash:files",[])
        out["dryad"]={"status":"METADATA_READ","version_link":v,"file_count":len(entries),"files":[]}
        for entry in entries:
            name=entry.get("path") or entry.get("name") or ""
            rec={"name":name,"size":entry.get("size"),"digest":entry.get("digest"),"digest_type":entry.get("digestType")}
            # source-native file links only; no raw genotype data in log.
            link=entry.get("_links",{}).get("stash:download",{}).get("href")
            if link and name.lower().endswith((".txt",".csv",".tsv")):
                try:
                    b=read(urljoin(API,link))
                    declared=entry.get("digest")
                    dt=entry.get("digestType","").lower().replace("-","")
                    if declared and dt in ("md5","sha1","sha256"):assert hashlib.new(dt,b).hexdigest()==declared
                    s=b.decode("utf-8-sig",errors="strict").splitlines()
                    first=s[0]
                    rec.update(status="HEADER_READ",bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),line_count=len(s),header=re.sub(r"\b\d+(?:[.,]\d+)?\b","<NUM>",first)[:800])
                except Exception as e:rec.update(fail(e))
            out["dryad"]["files"].append(rec)
    except Exception as e:out["dryad"]=fail(e)
    a.output.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n");print(json.dumps(out,sort_keys=True),flush=True)
if __name__=="__main__":main()
