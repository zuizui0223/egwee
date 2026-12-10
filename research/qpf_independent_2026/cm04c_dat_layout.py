#!/usr/bin/env python3
"""CM04C: source-only author input layout, never export allele values."""
import hashlib,json,re
from collections import Counter
from pathlib import Path
import cm04a_mating_source as ms
def inspect(b):
    lines=[x.rstrip() for x in b.decode("utf-8-sig").splitlines() if x.strip()]
    assert len(lines)>2
    body=[s.split() for s in lines[2:]]
    formats=Counter(tuple(len(v) for v in r) for r in body)
    sizes=Counter(len(r) for r in body)
    # family index and seven contiguous four-character allele codes
    good=all(len(r)==8 and r[0].isdigit() and all(re.fullmatch(r"[0-9]{4}",x) for x in r[1:]) for r in body)
    out={"headers":lines[:2],"body_rows":len(body),"token_counts":dict(sizes),
         "token_width_patterns":{",".join(map(str,k)):v for k,v in formats.items()},
         "seven_four_digit_loci":good}
    if not good:return out
    groups={}
    seq=[]
    for r in body:
        key=r[0]
        if not seq or seq[-1]!=key:seq.append(key)
        groups.setdefault(key,[]).append(r[1:])
    z=lambda x:all(c=="0" for t in x for c in t)
    out.update(families=len(groups),contiguous=len(seq)==len(groups),
       allzero_first=sum(z(rr[0]) for rr in groups.values()),
       allzero_nonfirst=sum(z(row) for rr in groups.values() for row in rr[1:]),
       allzero_rows=sum(z(row) for rr in groups.values() for row in rr),
       family_block_size_range=[min(map(len,groups.values())),max(map(len,groups.values()))],
       possible_progeny_rows_after_first=len(body)-len(groups),
       complete_nonfirst_loci=sum("0" not in t for rr in groups.values() for row in rr[1:] for t in row),
       complete_first_loci=sum("0" not in t for rr in groups.values() for t in rr[0]))
    return out
def main():
    m=ms.source();fs=[f for f in m["files"] if f["key"].lower().endswith(".dat")];assert len(fs)==23
    out=[]
    for f in fs:
        b=ms.raw(f);r=inspect(b);r.update(bytes=len(b),sha256=hashlib.sha256(b).hexdigest());out.append(r)
    # Keep source checksums and format summaries, without naming populations.
    summary={"status":"CM04C_DAT_LAYOUT_COMPLETE","file_count":len(fs),"layouts":out,
       "all_seven_four_digit_loci":all(x["seven_four_digit_loci"] for x in out),
       "body_rows_total":sum(x["body_rows"] for x in out),
       "effect_computed":False}
    if summary["all_seven_four_digit_loci"]:
        for k in ("families","allzero_first","allzero_nonfirst","allzero_rows","possible_progeny_rows_after_first","complete_nonfirst_loci","complete_first_loci"):
            summary[k+"_total"]=sum(r[k] for r in out)
        summary["all_contiguous"]=all(x["contiguous"] for x in out)
    Path("cm04c_dat_layout.json").write_text(json.dumps(summary,indent=2,sort_keys=True)+"\n");print(json.dumps(summary,sort_keys=True),flush=True)
if __name__=="__main__":main()
