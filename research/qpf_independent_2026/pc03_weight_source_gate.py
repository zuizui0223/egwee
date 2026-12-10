#!/usr/bin/env python3
"""PC03 source-only field/author-code check, no response analysis."""
import json,re,hashlib
from collections import Counter,defaultdict
from audit_qpf007_partner_parentage_ids import author_bytes,tabular,FILE_MAIN
from audit_qpf007_published_author_code_roles import code_source

def main():
    b=author_bytes()
    # Restrict original table inspection to schema and treatment labels.
    h,rows=tabular(b[FILE_MAIN],("session","ID_full"))
    g=defaultdict(set)
    for s,i in rows:g[s].add(i)
    assert len(rows)==160 and len(g)==16 and all(len(x)==10 for x in g.values())
    # Only original author code, no raw outcome values.
    src,sha,n=code_source()
    assert sha=="a8e47abb7b2b4e7d6f85574fa6444eddd35a2bf0537592eccb4354fabb2402e9"
    lines=src.splitlines()
    excerpt=[]
    # Original R source: early input formatting block, inspect definitions only.
    for i,l in enumerate(lines[:300]):
        if re.search(r"SR_all|germin|nbGr|seed|SR_out|repro|poll_treat",l,re.I):
            excerpt.append({"line":i+1,"code":l[:240]})
    out={"status":"PC03_SCHEMA_ONLY_COMPLETE","headers_relevant":[x for x in h["headers"] if re.search(r"seed|germ|nbgr|fruit|fruct|repro|sr_|fitness|poll_treat",x,re.I)],"session_count":len(g),"raw_treatment_column_candidates":[x for x in h["headers"] if re.search(r"treat|pollin|^cond|^nb_b",x,re.I)],"author_script_sha256":sha,"author_script_definition_excerpts":excerpt[:100],"outcome_statistics_computed":False}
    print(json.dumps(out,sort_keys=True),flush=True)
if __name__=="__main__":main()
