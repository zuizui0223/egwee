#!/usr/bin/env python3
"""SC01C: relaxed bounds conditional on explicitly named published counts."""
import argparse, hashlib, io, json, math, zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
from sc01a_independent_si_source import read,BASE,FILES,NS
from sc01b_ligustrum_parentage_bounds import SHA,table_rows,integer,NAMED,FATHER,SC,GA,GB,norm,ck
N=123
def bound(l):
    ck(len(l)==N and min(l)>=0 and sum(l)<=1+1e-12,"invalid lower bounds")
    rem=max(0,1-sum(l));q=sorted(l)
    a,b=0.,1.
    for _ in range(100):
        mid=(a+b)/2
        if sum(max(x,mid) for x in q)>1:b=mid
        else:a=mid
    z=[max(x,(a+b)/2) for x in q]
    ck(abs(sum(z)-1)<1e-10,"water-fill normalization")
    smin=sum(x*x for x in z)
    smax=sum(x*x for x in q)+2*max(q)*rem+rem*rem
    ck(smin<=smax+1e-10,"invalid bound")
    return [1/smax,1/smin]
def analyze(tab,lev):
    R=table_rows(tab);ck(len(R)==14 and all(len(r)==27 for r in R[3:]),"layout")
    names={j:norm(R[1][j]) for j in NAMED};ck(len(set(names.values()))==10,"named father roster")
    rows=[];current=None
    for r in R[3:13]:
        m=next((j for j,v in names.items() if v==norm(r[1])),None);ck(m is not None,"maternal label")
        if r[2].strip():current=norm(r[2])
        ck(current in ("GA","GB","SC"),"group")
        ck((m in SC)==(current=="SC") and (m in GA)==(current=="GA") and (m in GB)==(current=="GB"),"group alignment")
        c={j:integer(r[j]) for j in FATHER}
        n=integer(r[18],True)+integer(r[19],True)
        s=integer(r[22],True)+integer(r[23],True)
        ck(n>0 and c[m]==s and sum(c.values())<=n,"count reconciliation")
        rows.append((m,current,c,n,s))
    ck(len({x[0] for x in rows})==10,"unique mothers")
    deficit=[n-sum(c.values()) for m,g,c,n,s in rows]
    ck(deficit==([0,10,0,0,0,0,0,0,0,0] if lev==95 else [0]*10),"known deficit changed")
    total=sum(x[3] for x in rows);ck(total==(903 if lev==95 else 1038),"reported assigned total changed")
    out={"reported_assigned_total":total,"explicit_father_count_sum":sum(sum(x[2].values()) for x in rows),"known_named_father_sum":sum(sum(x[2][j] for j in NAMED) for x in rows)}
    for mode in ("equal_mother","reported_assigned_offspring_weighted"):
        u={m:(.1 if mode=="equal_mother" else n/total) for m,g,c,n,s in rows}
        v={j:sum(u[m]*c[j]/n for m,g,c,n,s in rows) for j in NAMED}
        l=[v[j] for j in NAMED]+[0.]*(N-len(NAMED))
        w=[(u[j]+v[j])/2 for j in NAMED]+[0.]*(N-len(NAMED))
        out[mode]={"paternal_D_relaxed_bounds":bound(l),"combined_D_relaxed_bounds":bound(w),
          "paternal_named_mass":sum(v.values()),"named_SC_paternal_share_lower":sum(v[j] for j in SC),
          "named_SC_paternal_share_upper":sum(v[j] for j in SC)+(1-sum(v.values())),
          "reported_self_fraction":sum(u[m]*s/n for m,g,c,n,s in rows)}
    for g in ("GA","GB","SI_all"):
        rr=[x for x in rows if x[1]==g or (g=="SI_all" and x[1]!="SC")]
        n=sum(x[3] for x in rr); sc=sum(sum(x[2][j] for j in SC) for x in rr)
        # Only known named counts are treated as certain, all else arbitrary.
        unresolved=n-sum(sum(x[2][j] for j in NAMED) for x in rr)
        out[g+"_named_SC_sire_share_bounds_all_assigned"]=[sc/n,(sc+unresolved)/n]
    return out
def main():
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    try:
        assert abs(bound([1/N]*N)[0]-N)<1e-8
        assert bound([1.]+[0.]*(N-1))==[1.,1.]
        b=read(BASE+FILES[1]);ck(hashlib.sha256(b).hexdigest()==SHA,"source hash")
        with zipfile.ZipFile(io.BytesIO(b)) as z:r=ET.fromstring(z.read("word/document.xml"))
        tabs=r.findall(".//w:tbl",NS);ck(len(tabs)==2,"table count")
        p0=315/1209
        result={"status":"SC01C_RELAXED_SAMPLE_BOUNDS_COMPLETE","SC01B_status_unchanged":"SOURCE_OR_SCHEMA_STOP",
          "tables":{str(lev):analyze(t,lev) for lev,t in zip([95,80],tabs)},
          "published_1209_sample_top_sire_upper_D":{"known_count":315,"min_share":p0,
            "arbitrary_donors":1/p0**2,"candidate_123":1/(p0*p0+(1-p0)**2/(N-1))},
          "actual_Ne_estimated":False,"confidence_intervals":False,"raw_rows_or_genotype_ids_exported":False}
    except Exception as e:result={"status":"SC01C_STOP","reason":type(e).__name__+": "+str(e)[:200]}
    a.output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print(json.dumps(result,sort_keys=True),flush=True)
    return 0 if result["status"]=="SC01C_RELAXED_SAMPLE_BOUNDS_COMPLETE" else 1
if __name__=="__main__":raise SystemExit(main())
