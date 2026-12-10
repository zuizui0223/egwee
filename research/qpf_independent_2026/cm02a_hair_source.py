#!/usr/bin/env python3
"""CM02A official Zenodo source/schema audit only."""
import csv,hashlib,io,json,re,zipfile
from pathlib import Path
from urllib.request import urlopen,Request
from urllib.parse import urlparse
from xml.etree import ElementTree as ET
RECORD=15803003
API=f"https://zenodo.org/api/records/{RECORD}"
MAX=8_000_000
def read(url,limit=MAX):
    p=urlparse(url)
    if p.scheme!="https" or p.netloc!="zenodo.org" or not (url==API or url.startswith(API+"/files/") or url.startswith(f"https://zenodo.org/records/{RECORD}/files/")):raise ValueError("unexpected source URL")
    with urlopen(Request(url,headers={"User-Agent":"EGWEE-CM02A-source-audit"}),timeout=24) as r:b=r.read(limit+1)
    if len(b)>limit:raise ValueError("oversized")
    return b
def load():
    m=json.loads(read(API))
    assert m["id"]==RECORD and m["doi"]==f"10.5281/zenodo.{RECORD}"
    return m
def raw(f):
    b=read(f["links"].get("self") or f["links"]["content"])
    assert len(b)==f["size"] and f["checksum"]=="md5:"+hashlib.md5(b).hexdigest()
    return b
def schema(name,b):
    ext=Path(name).suffix.lower()
    if ext in (".csv",".tsv",".txt"):
        s=b.decode("utf-8-sig")
        if "readme" in name.lower():return {"codebook_excerpt":s[:5000]}
        try:d=csv.Sniffer().sniff(s[:3000],delimiters=",\t;")
        except csv.Error:return {"text_line_count":len(s.splitlines()),"structured_header_unverified":True}
        it=csv.reader(io.StringIO(s),d);header=next(it)
        return {"headers":header[:160],"n_data_rows":sum(bool(r) for r in it)}
    if ext==".xlsx":
        import openpyxl
        w=openpyxl.load_workbook(io.BytesIO(b),read_only=True,data_only=True)
        out={"worksheets":[{"name":s.title,"rows":s.max_row,"columns":s.max_column,"header":[str(x)[:100] if x is not None else None for x in next(s.values)][:160]} for s in w]}
        if "retraction dataset" in w.sheetnames:
            from collections import Counter,defaultdict
            s=w["retraction dataset"]
            rr=list(s.values)[1:]
            groups=defaultdict(list)
            for p,t,a,L in rr:groups[str(p)].append((t,a,L))
            out["retraction_structure_only"]={"row_count":len(rr),"population_count":len(groups),"time_values":sorted(set(str(r[1]) for r in rr)),"column_types":[dict(Counter(type(r[j]).__name__ for r in rr)) for j in range(4)],"missing_counts":[sum(r[j] is None for r in rr) for j in range(4)],"population_time_multiplicity":sorted([sorted(Counter(str(x[0]) for x in v).values()) for v in groups.values()]),"consistent_autonomy_groups":sum(len({x[1] for x in v})==1 for v in groups.values()),"autonomy_unit_check_fraction":sum(isinstance(r[2],(float,int)) and 0<=r[2]<=1 for r in rr),"finite_nonnegative_length_count":sum(isinstance(r[3],(float,int)) and r[3]>=0 for r in rr)}
        return out
    if ext==".r":
        lines=b.decode("utf-8-sig").splitlines()
        # Original code references only; no execution.
        return {"code_lines":len(lines),"input_and_grouping_definitions":[{"line":i+1,"text":l[:220]} for i,l in enumerate(lines) if re.search(r"read[._]|group_by\(|summari[sz]e\(|filter\(|mutate\(",l)][:50]}
    return {}
def main():
    import argparse
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    out={"status":"CM02A_SCHEMA_ONLY","outcomes_computed":False,"raw_rows_exported":False,"files":[]}
    try:
        m=load();out["title"]=m["metadata"]["title"];out["doi"]=m["doi"]
        entries=m["files"];assert len(entries)<=100
        eligible=[f for f in entries if Path(f["key"]).suffix.lower() in (".csv",".tsv",".txt",".xlsx",".r") and 0<f["size"]<=MAX]
        assert len(eligible)<=25
        for f in entries:
            z={k:f.get(k) for k in ("key","size","checksum")}
            if f in eligible:
                try:
                    b=raw(f);z.update(sha256=hashlib.sha256(b).hexdigest(),status="SCHEMA_READ",schema=schema(f["key"],b))
                except Exception as e:z.update(status="ACCESS_OR_SCHEMA_STOP",reason=type(e).__name__+": "+str(e)[:160])
            else:z["status"]="NOT_IN_BOUNDED_TABULAR_SCOPE"
            out["files"].append(z)
    except Exception as e:out.update(status="CM02A_SOURCE_STOP",reason=type(e).__name__+": "+str(e)[:160])
    a.output.write_text(json.dumps(out,indent=2,sort_keys=True)+"\n");print(json.dumps(out,sort_keys=True),flush=True)
if __name__=="__main__":main()
