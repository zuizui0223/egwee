#!/usr/bin/env python3
"""SC01B: published parentage-count bounds; no whole-population reproductive weights."""
from collections import Counter
import argparse,hashlib,io,json,math,re,statistics,zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
from sc01a_independent_si_source import read,BASE,FILES,NS,text
SHA="a190d01567d9e34228f46ce40fb39c8b385cc17e3bed38c2f33f6ab0038c7bb1"
NAMED=[3,4,5,7,8,9,10,11,12,13]
POOL=[6,14,15]
FATHER=list(range(3,16))
SC=[7,8]
GA=[3,4,5,6];GB=[9,10,11,12,13,14]
CANDIDATES=123
def ck(cond,reason):
    if not cond:raise ValueError(reason)
def norm(s):return re.sub(r"\s+","",s).replace("−","-").replace("–","-")
def integer(s,zero=False):
    x=norm(s)
    if x in ("","-") and zero:return 0
    ck(bool(re.fullmatch(r"\d+",x)),"noninteger/missing count in required source cell")
    return int(x)
def table_rows(tab):
    return [[text(c) for c in r.findall("w:tc",NS)] for r in tab.findall("w:tr",NS)]
def parse(tab,level):
    R=table_rows(tab)
    ck(len(R)==14 and all(len(r)==27 for r in R[3:]),"unexpected S3 table dimensions")
    ck(R[0][0].strip()==("a" if level==95 else "b"),"table letter mismatch")
    ck(str(level) in " ".join(R[1]),"confidence header mismatch")
    ck(len(R[1])==22 or len(R[1])==20 or len(R[1])==21 or len(R[1])==23 or len(R[1])==27 or len(R[1])==19,"header dimensions")
    # Header first 16 physical cells have gridSpan 1; remaining stage columns are merged.
    H=R[1]
    ck(len(H)>=16 and "Genotype" in H[2],"missing genotype header")
    names={j:norm(H[j]) for j in NAMED}
    ck(len(set(names.values()))==10 and all(names.values()),"father label uniqueness")
    k={}
    for j in POOL:
        ss=re.findall(r"\d+",H[j])
        k[j]=int(ss[0]) if len(ss)==1 else None
    # Treat explicitly enumerated other father genotypes as separate categories.
    # If unclear/invalid, retain full-candidate conservative bound per pool.
    valid=all(x is not None and x>=0 for x in k.values()) and sum(x for x in k.values() if x is not None)<=CANDIDATES-10
    rows=[]; current=None
    for ix,r in enumerate(R[3:13]):
        m=norm(r[1])
        ck(m in names.values(),"maternal label absent from named sire columns")
        mid=next(j for j,name in names.items() if name==m)
        if r[2].strip():current=norm(r[2])
        ck(current in ("GA","GB","SC"),"unexpected maternal phenotype")
        ck((mid in SC)==(current=="SC") and (mid in GA)==(current=="GA") and (mid in GB)==(current=="GB"),"maternal phenotype/name mismatch")
        c={j:integer(r[j]) for j in FATHER}
        stage=[integer(r[j],zero=True) for j in range(16,24)]
        for t in [0,1]:
            g,a,p,s=(stage[t],stage[2+t],stage[4+t],stage[6+t])
            ck(g>=a>=p>=s>=0,"stage denominator nesting")
            if g==0:ck(a==p==s==0,"nonzero assignments in absent stage")
            else:
                ck(all(norm(r[j+t]) not in ("","-") for j in [18,20,22]),"missing count in present stage")
        ck(sum(c.values())==sum(stage[2:4]),"father/assigned count mismatch")
        ck(sum(c[j] for j in FATHER if j!=15)==sum(stage[4:6]),"phenotyped father count mismatch")
        ck(c[mid]==sum(stage[6:8]),"self diagonal mismatch")
        rows.append(dict(m=mid,phen=current,c=c,stage=stage))
    ck(len({r["m"] for r in rows})==10,"mother labels duplicated")
    ck(Counter(r["phen"] for r in rows)=={"GA":3,"SC":2,"GB":5},"maternal group roster")
    footer=R[13]
    for j in range(3,16):ck(integer(footer[j])==sum(r["c"][j] for r in rows),"father footer mismatch")
    for j in range(16,24):ck(integer(footer[j])==sum(r["stage"][j-16] for r in rows),"stage footer mismatch")
    stages=[sum(r["stage"][j] for r in rows) for j in range(8)]
    ck(stages[:2]==[498,711],"published stage counts differ")
    father_counts={j:sum(r["c"][j] for r in rows) for j in FATHER}
    if level==95:
        ck(sum(stages[6:])==201,"published self count differs")
        ck(sum(r["c"][r["m"]] for r in rows if r["phen"]=="SC")==200,"published SC self count differs")
        ck(max(father_counts[j] for j in NAMED)==315,"published largest named father differs")
    if valid:
        valid=all((k[j]>0 or father_counts[j]==0) and (k[j]<=father_counts[j] or father_counts[j]==0) for j in POOL)
    k_used={j:(max(1,k[j]) if valid else CANDIDATES-10) for j in POOL}
    return rows,k_used,{"header_pooled_counts":{str(j):k[j] for j in POOL},"header_counts_used":valid,
      "genotyped_stage_counts":stages[:2],"assigned_stage_counts":stages[2:4],"phenotyped_assignment_stage_counts":stages[4:6],
      "self_stage_counts":stages[6:8],"largest_named_sire":max(father_counts[j] for j in NAMED),
      "total_assigned":sum(stages[2:4]),"all_sampled":sum(stages[:2]),"unknown_phenotype_father_assigned":father_counts[15]}
def allocation(rows,mode,no_self=False):
    n={r["m"]:sum(r["c"].values()) for r in rows}
    ck(all(x>0 for x in n.values()),"empty assigned mother")
    u={m:(1/len(rows) if mode=="equal_mother" else a/sum(n.values())) for m,a in n.items()}
    v={j:0. for j in FATHER};selfing=0.
    for r in rows:
        m=r["m"];c=r["c"];d=n[m]-(c[m] if no_self else 0)
        if d<=0:return None
        for j in FATHER:
            v[j]+=u[m]*(0 if no_self and j==m else c[j])/d
        if not no_self:selfing+=u[m]*c[m]/d
    ck(abs(sum(v.values())-1)<1e-12,"paternal normalization")
    return u,v,selfing
def concentration(a,k):
    if a is None:return None
    u,v,s=a
    pp=sum(v[j]**2 for j in NAMED)
    cp=sum(((u[j]+v[j])/2)**2 for j in NAMED)
    # Pooled fathers never overlap named mothers, and different pools are disjoint.
    pmn=pp+sum(v[j]**2/k[j] for j in POOL)
    pmx=pp+sum(v[j]**2 for j in POOL)
    cmn=cp+sum(v[j]**2/(4*k[j]) for j in POOL)
    cmx=cp+sum(v[j]**2/4 for j in POOL)
    ck(0<pmn<=pmx<=1+1e-12 and 0<cmn<=cmx<=1+1e-12,"invalid concentration bounds")
    return {"paternal_D":[1/pmx,1/pmn],"combined_D":[1/cmx,1/cmn],
      "selfing":s,"named_SC_combined_share":sum((u[j]+v[j])/2 for j in SC),
      "named_SC_paternal_share":sum(v[j] for j in SC)}
def analysis(rows,k,meta):
    out={}
    for mode in ("equal_mother","assigned_offspring_weighted"):
        a=allocation(rows,mode);b=allocation(rows,mode,True)
        o=concentration(a,k);z=concentration(b,k)
        loose=concentration(a,{j:CANDIDATES-10 for j in POOL})
        result={"observed":o,"no_self_resampling":z,"observed_loose_pool_bound":loose}
        if z is not None:
            result["no_self_minus_observed_combined_D"]=[z["combined_D"][0]-o["combined_D"][1],z["combined_D"][1]-o["combined_D"][0]]
            result["no_self_minus_observed_SC_combined_share"]=z["named_SC_combined_share"]-o["named_SC_combined_share"]
        out[mode]=result
    for g in ("GA","GB","SI_all"):
        rr=[r for r in rows if r["phen"]==g or (g=="SI_all" and r["phen"]!="SC")]
        total=sum(sum(r["c"].values())-r["c"][r["m"]] for r in rr)
        sc=sum(sum(r["c"][j] for j in SC) for r in rr)
        out[g+"_SC_sire_among_assigned_outcross"]={"count":sc,"denominator":total,"fraction":sc/total}
    def upper(total):
        p=meta["largest_named_sire"]/total
        ck(p>=1/CANDIDATES,"largest sire lower bound below uniform")
        return {"minimum_top_sire_share":p,"maximum_paternal_D":1/(p*p+(1-p)**2/(CANDIDATES-1))}
    out["largest_sire_bound_assigned"]=upper(meta["total_assigned"])
    out["largest_sire_bound_all_sampled_including_unassigned"]=upper(meta["all_sampled"])
    return out
def self_test():
    # Two pooled classes, one named mother; exact uniform-vs-concentrated witness.
    v={j:0. for j in FATHER};u={j:0. for j in NAMED};u[3]=1.
    v[3]=.5;v[6]=.5
    x=concentration((u,v,.5),{6:2,14:1,15:1})
    ck(abs(x["combined_D"][0]-1/(.75**2+.25**2))<1e-12,"test upper S")
    ck(abs(x["combined_D"][1]-1/(.75**2+.25**2/2))<1e-12,"test lower S")
    print("SC01B_SYNTHETIC_PASS",flush=True)
def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true");p.add_argument("--output",type=Path);a=p.parse_args()
    if a.self_test:self_test();return 0
    if a.output is None:p.error("--output required")
    try:
        b=read(BASE+FILES[1]);ck(len(b)==29800 and hashlib.sha256(b).hexdigest()==SHA,"source bytes mismatch")
        with zipfile.ZipFile(io.BytesIO(b)) as z:r=ET.fromstring(z.read("word/document.xml"))
        tabs=r.findall(".//w:tbl",NS);ck(len(tabs)==2,"table count mismatch")
        out={}
        for level,t in zip([95,80],tabs):
            rows,k,meta=parse(t,level);out[str(level)]={"source_checks":meta,"results":analysis(rows,k,meta)}
        result={"status":"SC01B_PUBLISHED_PARENTAGE_BOUNDS_COMPLETE","source_sha256":SHA,"candidate_genotypes":CANDIDATES,
          "maternal_genotypes":10,"study_programmes":1,"tables":out,"new_field_data":False,"actual_Ne_estimated":False,
          "maternal_lifetime_output_available":False,"raw_rows_or_genotype_ids_exported":False,"confidence_intervals":False}
    except Exception as e:result={"status":"SC01B_SOURCE_OR_SCHEMA_STOP","reason":type(e).__name__+": "+str(e)[:200]}
    a.output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n");print(json.dumps(result,sort_keys=True),flush=True)
    return 0 if result["status"]=="SC01B_PUBLISHED_PARENTAGE_BOUNDS_COMPLETE" else 1
if __name__=="__main__":raise SystemExit(main())
