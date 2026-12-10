#!/usr/bin/env python3
"""CM05A: official open-access article table and supplementary source audit."""
import argparse,hashlib,io,json,re,subprocess,tempfile,zipfile
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.parse import urlparse,urlencode
from xml.etree import ElementTree as ET
BASE="https://www.ebi.ac.uk/europepmc/webservices/rest/PMC6791181/"
TARGET="evl3136-sup-0001-suppmat.pdf"
def read(u,cap):
    p=urlparse(u)
    if p.scheme!="https" or p.hostname not in {"www.ebi.ac.uk","zenodo.org"}:raise ValueError("unexpected source host")
    with urlopen(Request(u,headers={"User-Agent":"EGWEE-CM05A-source-audit"}),timeout=35) as r:
        b=r.read(cap+1)
    if len(b)>cap:raise ValueError("size cap")
    return b
def norm(x):return re.sub(r"[^a-z0-9]","",x.casefold())
def main():
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    out={"status":"CM05A_SOURCE_AUDIT_COMPLETE","effect_computed":False}
    try:
        b=read(BASE+"fullTextXML",6_000_000)
        r=ET.fromstring(b)
        ids=[(e.attrib.get("pub-id-type"),e.text) for e in r.findall(".//article-meta/article-id")]
        assert ("doi","10.1002/evl3.136") in ids
        t=[]
        for tw in r.findall(".//table-wrap"):
            label="".join(tw.find("label").itertext()) if tw.find("label") is not None else ""
            cap=" ".join(tw.find("caption").itertext()) if tw.find("caption") is not None else ""
            if norm(label)=="table1" or "geography of population genomic diversity" in cap.lower():
                t.append({"label":label,"caption":cap,"rows":[[" ".join("".join(c.itertext()).split()) for c in tr if c.tag in ("td","th")] for tr in tw.findall(".//tr")]})
        assert len(t)==1
        out["article"]={"status":"TABLE1_XML_READ","sha256":hashlib.sha256(b).hexdigest(),"table":t[0]}
    except Exception as e:out["article"]={"status":"SOURCE_STOP","reason":type(e).__name__+": "+str(e)[:160]}
    try:
        b=read(BASE+"supplementaryFiles",12_000_000)
        with zipfile.ZipFile(io.BytesIO(b)) as z:
            members=[n for n in z.namelist() if Path(n).name.lower()==TARGET]
            if len(members)!=1:
                out["supplement_manifest"]=[Path(n).name for n in z.namelist()][:40]
                raise ValueError("exact supplement basename not unique")
            q=z.getinfo(members[0]);assert 0<q.file_size<5_000_000
            pdf=z.read(members[0])
        assert pdf.startswith(b"%PDF")
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/"sup.pdf";f.write_bytes(pdf)
            s=subprocess.check_output(["pdftotext","-layout","-f","1","-l","2",str(f),"-"],timeout=20).decode()
        out["supplement"]={"status":"PDF_TEXT_READ","zip_sha256":hashlib.sha256(b).hexdigest(),"sha256":hashlib.sha256(pdf).hexdigest(),"bytes":len(pdf),"pages_1_2_text":s[:15000],"visual_page_verified":False}
    except Exception as e:out["supplement"]={"status":"SOURCE_STOP","reason":type(e).__name__+": "+str(e)[:160]}
    try:
        q=urlencode({"q":'"10.5061/dryad.p6k0mq3"',"size":10})
        j=json.loads(read("https://zenodo.org/api/records?"+q,2_000_000))
        matches=[h for h in j.get("hits",{}).get("hits",[]) if "selfing ability and drift load evolve with range expansion" in h.get("metadata",{}).get("title","").casefold()]
        out["mirror"]={"status":"SEARCH_COMPLETE","matches":[{"id":h["id"],"doi":h.get("doi"),"files":[{k:f.get(k) for k in ("key","size","checksum")} for f in h.get("files",[])]} for h in matches]}
    except Exception as e:out["mirror"]={"status":"SOURCE_STOP","reason":type(e).__name__+": "+str(e)[:160]}
    a.output.write_text(json.dumps(out,indent=2,sort_keys=True)+"\n");print(json.dumps(out,sort_keys=True),flush=True)
if __name__=="__main__":main()
