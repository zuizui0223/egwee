#!/usr/bin/env python3
"""Source-only identifier and original formatter diagnostic."""
import csv,hashlib,io,json,re
from collections import Counter
from pathlib import Path
import cm04a_mating_source as ms
SHA="cbdc0d485b831899663477970e2db6566ef1509455d60e1b9de64a332fa6c4e4"
LOCI=("Blue120","Green528","Yellow723","Yellow885","Blue568","Green139","Red158")
def main():
    m=ms.source()
    fs={f["key"]:f for f in m["files"]}
    b=ms.raw(fs["microsatellite genotypes.csv"]);assert hashlib.sha256(b).hexdigest()==SHA
    rr=list(csv.DictReader(io.StringIO(b.decode("utf-8-sig"),newline="")))
    keys=[tuple(r[k].strip() for k in ("Pop","Mom","ID")) for r in rr]
    mk={"","na","nan","n/a","0","-9","-999"}
    ids=Counter(k[2] for k in keys)
    stats={}
    for i,k in enumerate(("Pop","Mom","ID")):
        stats[k]={"blank":sum(not x[i] for x in keys),"zero":sum(x[i]=="0" for x in keys),"other_missing_like":sum(x[i].casefold() in mk-{"","0"} for x in keys),"unique":len({x[i] for x in keys})}
    id_quality={}
    for v,n in sorted(ids.items()):
        if not re.fullmatch(r"\d{1,2}",v) and v.casefold() not in mk:label="OTHER"
        else:label=v or "<BLANK>"
        rows=[r for r,k in zip(rr,keys) if k[2]==v]
        valid=sum(all(r[f"{l}.{j}.size"].strip().casefold() not in mk for j in range(1,5)) for r in rows for l in LOCI)
        z=id_quality.setdefault(label,{"rows":0,"complete_locus_calls":0})
        z["rows"]+=n;z["complete_locus_calls"]+=valid
    fmt=ms.raw(fs["MLTET_formatter.Rd"]).decode("utf-8-sig")
    dats=[f for f in fs.values() if f["key"].lower().endswith(".dat")]
    out={"status":"CM04B_KEY_DIAGNOSTIC_COMPLETE","row_count":len(rr),"key_stats":stats,"unique_composite":len(set(keys)),
      "duplicate_composite_row_excess":len(keys)-len(set(keys)),"id_ordinal_quality":id_quality,
      "formatter_code":fmt[:5000],"formatter_sha256":hashlib.sha256(fmt.encode()).hexdigest(),"dat_count":len(dats),
      "outcomes_computed":False,"raw_biological_ids_exported":False}
    Path("cm04b_key_diagnostic.json").write_text(json.dumps(out,indent=2,sort_keys=True)+"\n");print(json.dumps(out,sort_keys=True),flush=True)
if __name__=="__main__":main()
