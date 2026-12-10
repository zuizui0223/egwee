#!/usr/bin/env python3
"""SC01B separate count reconciliation diagnostic; no new ecological metric."""
import hashlib,io,json,re,zipfile
from xml.etree import ElementTree as ET
from sc01a_independent_si_source import read,BASE,FILES,NS,text
from sc01b_ligustrum_parentage_bounds import SHA,table_rows,integer,NAMED,POOL,FATHER,SC,norm
def main():
    b=read(BASE+FILES[1]);assert hashlib.sha256(b).hexdigest()==SHA
    with zipfile.ZipFile(io.BytesIO(b)) as z:r=ET.fromstring(z.read("word/document.xml"))
    out={}
    for lev,t in zip([95,80],r.findall(".//w:tbl",NS)):
        R=table_rows(t);H=R[1];names={j:norm(H[j]) for j in NAMED}
        ck=[];sums=[0]*21
        for i,row in enumerate(R[3:13]):
            a=[integer(row[j],zero=j>=16) for j in range(3,24)]
            sums=[u+v for u,v in zip(sums,a)]
            f=sum(a[:13]);p=sum(a[:12]);assigned=sum(a[15:17]);phen=sum(a[17:19]);se=sum(a[19:21])
            m=next((j for j,v in names.items() if v==norm(row[1])),None)
            if m is None:raise ValueError("unmatched mother labels")
            ck.append({"row_number":i+1,"all_father_minus_assigned":f-assigned,
                "phenotyped_father_minus_reported":p-phen,"self_diagonal_minus_reported":a[m-3]-se})
        footer=[integer(R[13][j]) for j in range(3,24)]
        out[str(lev)]={"row_reconciliation":ck,"father_columns_sum":sum(sums[:13]),
           "reported_assigned_total":sum(sums[15:17]),"reported_genotyped_total":sum(sums[13:15]),
           "footer_mismatch_columns":[{"logical_column":j+3,"sum_minus_footer":x-y} for j,(x,y) in enumerate(zip(sums,footer)) if x!=y],
           "pooled_category_header_counts":[re.findall(r"\d+",H[j]) for j in POOL],
           "raw_rows_exported":False}
    print(json.dumps({"status":"SC01B_COUNT_RECONCILIATION_ONLY","tables":out,"new_ecological_effect_computed":False},sort_keys=True),flush=True)
if __name__=="__main__":main()
