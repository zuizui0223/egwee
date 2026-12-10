#!/usr/bin/env python3
"""CM04A2: exact source key diagnosis and publisher supplement access, no effects."""
import argparse,csv,hashlib,io,json,re,zipfile
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.parse import urlparse,urlencode
from xml.etree import ElementTree as ET
from collections import Counter
import openpyxl
import cm04a_mating_source as ms
from cm03a_pollen_source import load_source as ps
SHA="cbdc0d485b831899663477970e2db6566ef1509455d60e1b9de64a332fa6c4e4"
POLL_SHA="b81b77248b75330049e1ddd8ae026db127f838e979620a0415a5addb9a7e8f27"
SUP="ajb21342-sup-0001-AppendixS1.docx"
NS={"w":"http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
def safe(u,cap=8_000_000):
    p=urlparse(u)
    if p.scheme!="https" or p.hostname not in {"bsapubs.onlinelibrary.wiley.com","onlinelibrary.wiley.com","zenodo.org"}:raise ValueError("unexpected URL")
    with urlopen(Request(u,headers={"User-Agent":"EGWEE-CM04A2-source-audit"}),timeout=18) as r:
        b=r.read(cap+1)
    if len(b)>cap:raise ValueError("size cap")
    return b
def txt(c):return " ".join(t.text or "" for t in c.findall(".//w:t",NS)).strip()
def patt(s):return re.sub(r"[A-Z]","A",re.sub(r"[a-z]","a",re.sub(r"[0-9]","9",s)))[:80]
def norm(s):return re.sub(r"[^a-z0-9]","",s.casefold())
def main():
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    out={"status":"CM04A2_SOURCE_ONLY_COMPLETE","outcomes_computed":False,"population_ids_exported":False}
    try:
        b,m=ps();assert hashlib.sha256(b).hexdigest()==POLL_SHA
        w=openpyxl.load_workbook(io.BytesIO(b),read_only=True,data_only=True);it=iter(w["PopVis Rates_ PL_Depletion"].values);h=next(it);assert h[:3]==("Population","Latitude","Longitude")
        pr=[r for r in it if r[0] is not None];P={str(r[0]).strip() for r in pr};assert len(P)==len(pr)==23
        m=ms.source();f=next(f for f in m["files"] if f["key"]=="microsatellite genotypes.csv")
        b=ms.raw(f);assert hashlib.sha256(b).hexdigest()==SHA
        g=list(csv.DictReader(io.StringIO(b.decode("utf-8-sig"),newline="")));G={r["Pop"].strip() for r in g};assert len(G)==23
        assert len(g)==1755
        pn={norm(x) for x in P};gn={norm(x) for x in G}
        out["key_diagnostic"]={"population_counts":[len(P),len(G)],"exact_overlap":len(P&G),"normalized_overlap":len(pn&gn),"normalization_unique_both":len(pn)==len(gn)==23,"pollen_key_patterns":dict(Counter(patt(x) for x in P)),"genotype_key_patterns":dict(Counter(patt(x) for x in G)),"unique_offspring_ids":len({r["ID"] for r in g}),"unique_pop_mom_keys":len({(r["Pop"],r["Mom"]) for r in g})}
        attempts=[]
        for host in ["bsapubs.onlinelibrary.wiley.com","onlinelibrary.wiley.com"]:
            u=f"https://{host}/doi/suppl/10.1002/ajb2.1342/supinfo/{SUP}"
            try:
                b=safe(u,500_000)
                with zipfile.ZipFile(io.BytesIO(b)) as z:r=ET.fromstring(z.read("word/document.xml"))
                tables=[]
                for tab in r.findall(".//w:tbl",NS):
                    rows=[[txt(c) for c in tr.findall("w:tc",NS)] for tr in tab.findall("w:tr",NS)]
                    if rows:tables.append({"row_count":len(rows),"header":rows[0],"columns_range":[min(map(len,rows)),max(map(len,rows))]})
                    # Inspect source key only, never print IDs or numeric response cells.
                    matches=[(j,c) for j,c in enumerate(rows[0]) if norm(c) in {"population","pop","popid","populationid"}] if rows else []
                    if len(matches)==1:
                        j=matches[0][0];kk={row[j].strip() for row in rows[1:] if len(row)>j and row[j].strip()}
                        tables[-1]["key_audit"]={"unique":len(kk),"exact_overlap_genotype":len(kk&G),"exact_overlap_pollen":len(kk&P),"normalized_overlap_pollen":len({norm(k) for k in kk}&pn)}
                out["supplement"]={"status":"DOCX_SCHEMA_READ","url":u,"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"tables":tables}
                break
            except Exception as e:attempts.append({"host":host,"reason":type(e).__name__+": "+str(e)[:140]})
        if "supplement" not in out:out["supplement"]={"status":"PUBLIC_SUPPLEMENT_ACCESS_STOP","attempts":attempts}
        try:
            q=urlencode({"q":'"10.5061/dryad.fn2z34ttw"',"size":10})
            j=json.loads(safe("https://zenodo.org/api/records?"+q))
            hits=j.get("hits",{}).get("hits",[])
            matching=[h for h in hits if "geographic cline in the ability to self-fertilize" in h.get("metadata",{}).get("title","").casefold()]
            out["autonomy_mirror_search"]={"status":"SEARCH_COMPLETE","total_hits":len(hits),"title_matched_records":[{"id":h["id"],"doi":h.get("doi"),"files":[{"key":f["key"],"size":f["size"],"checksum":f.get("checksum")} for f in h.get("files",[])]} for h in matching]}
        except Exception as e:out["autonomy_mirror_search"]={"status":"SEARCH_STOP","reason":type(e).__name__+": "+str(e)[:140]}
    except Exception as e:out.update(status="CM04A2_STOP",reason=type(e).__name__+": "+str(e)[:180])
    a.output.write_text(json.dumps(out,indent=2,sort_keys=True)+"\n");print(json.dumps(out,sort_keys=True),flush=True)
    return 0 if out["status"]=="CM04A2_SOURCE_ONLY_COMPLETE" else 1
if __name__=="__main__":raise SystemExit(main())
