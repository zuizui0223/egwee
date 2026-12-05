#!/usr/bin/env python3
"""ECH02B posthoc conditional thinning reference; no raw rows or identities."""
import json,math,subprocess
from collections import defaultdict
from pathlib import Path
import numpy as np
import run_ech02a_stage_transfer as base

LOCK="6e93c2e1f332c9c85f814e48507ec3aa831fa58f"
DRAWS=1999
EXPECTED=(0.32535998378551295,0.3215491527198387,
          0.04292642802942376,0.04299867082825558)
def operators(records,years):
    arr=np.asarray([r[2:5] for r in records],dtype=float)
    yr=np.asarray([r[1] for r in records])
    site=np.asarray([r[0] for r in records])
    blocks=[]
    for g in sorted(set(site)):
        tr=np.flatnonzero(site!=g);te=np.flatnonzero(site==g)
        mu=arr[tr].mean(axis=0);sd=arr[tr].std(axis=0)
        z=np.divide(arr-mu,sd,out=np.zeros_like(arr),where=sd>1e-12)
        X=np.column_stack([np.ones(len(records)),z[:,0],z[:,1]]+[(yr==y).astype(float) for y in years[1:]])
        ms=[]
        for use in (False,True):
            Q=np.column_stack([X,z[:,2]]) if use else X
            T=Q[tr];V=Q[te]
            penalty=np.eye(T.shape[1]);penalty[0,0]=0
            H=np.linalg.solve(T.T@T+penalty,T.T)
            ms.append((V,H))
        blocks.append((tr,te,ms))
    return blocks
def score(blocks,counts):
    Y=np.log1p(np.asarray(counts,dtype=float))
    if Y.ndim==1:Y=Y[:,None]
    errs=[np.zeros(Y.shape[1]),np.zeros(Y.shape[1])]
    for tr,te,ops in blocks:
        for j,(V,H) in enumerate(ops):
            pred=np.maximum(0,V@(H@Y[tr]))
            errs[j]+=np.sum((Y[te]-pred)**2,axis=0)
    a,b=errs[0]/len(Y),errs[1]/len(Y)
    if np.any(a<=0):raise base.Stop("ZERO_REFERENCE_MSE")
    return a,b,(a-b)/a
def allocate(initial,late,groups,rng,draws):
    output=np.zeros((len(initial),draws),dtype=np.int64)
    for inds in groups:
        inds=np.asarray(inds,dtype=int)
        colors=initial[inds]
        n=int(colors.sum());s=int(late[inds].sum())
        if s<0 or s>n:raise base.Stop("INVALID_SURVIVOR_TOTAL")
        if s==0:continue
        if s==n:output[inds,:]=colors[:,None]
        else:output[inds,:]=rng.multivariate_hypergeometric(colors,s,size=draws).T
        if not np.all(output[inds].sum(axis=0)==s):raise base.Stop("STRATUM_TOTAL_NOT_PRESERVED")
    if np.any(output>initial[:,None]) or np.any(output<0) or not np.all(output.sum(axis=0)==late.sum()):
        raise base.Stop("INVALID_THINNING_DRAW")
    return output
def interval(x):
    return [float(q) for q in np.quantile(x,[.025,.5,.975])]
def diagnose(records,years,draws=DRAWS,verify=True):
    initial=np.array([r[5] for r in records],dtype=np.int64)
    late=np.array([r[6] for r in records],dtype=np.int64)
    blocks=operators(records,years)
    a,b,early=score(blocks,initial);c,d,obs=score(blocks,late)
    vals=(float(a[0]),float(b[0]),float(c[0]),float(d[0]))
    if verify and any(abs(v-w)>1e-10 for v,w in zip(vals,EXPECTED)):
        raise base.Stop("ORIGINAL_MSE_NOT_REPRODUCED")
    strata=defaultdict(list)
    for i,r in enumerate(records):strata[(r[0],r[1])].append(i)
    strat=[strata[k] for k in sorted(strata)]
    obs=float(obs[0]);early=float(early[0])
    out={"source_circles":len(records),"source_seedlings":int(initial.sum()),
         "source_age8_alive":int(late.sum()),"source_site_year_strata":len(strat),
         "strata_with_initial_seedlings":int(sum(initial[g].sum()>0 for g in strat)),
         "strata_with_survivors":int(sum(late[g].sum()>0 for g in strat)),
         "strata_with_nontrivial_randomization":int(sum(0<late[g].sum()<initial[g].sum() and np.count_nonzero(initial[g])>1 for g in strat)),
         "original_scores_reproduced":verify,"original_MSE":list(vals),
         "observed_early_relative_gain":early,"observed_late_relative_gain":obs,
         "observed_early_minus_late":early-obs,
         "observed_survivor_positive_circles":int(np.count_nonzero(late)),
         "observed_within_circle_survivor_pairs":int(np.sum(late*(late-1)//2)),
         "references":{}}
    for name,groups,seed in (("site_year",strat,20261202),("global",[list(range(len(records)))],20261203)):
        sim=allocate(initial,late,groups,np.random.default_rng(seed),draws)
        _,_,g=score(blocks,sim)
        q=interval(g);pos=np.count_nonzero(sim,axis=0);pairs=np.sum(sim*(sim-1)//2,axis=0)
        out["references"][name]={"draws":draws,"seed":seed,"late_gain_q025_median_q975":q,
            "early_minus_late_q025_median_q975":interval(early-g),
            "observed_late_gain_percentile":float(np.mean(g<=obs)),
            "lower_tail_monte_carlo":float((1+np.sum(g<=obs))/(draws+1)),
            "observed_relation":"BELOW_REFERENCE" if obs<q[0] else "ABOVE_REFERENCE" if obs>q[2] else "WITHIN_REFERENCE",
            "survivor_positive_circles_q025_median_q975":interval(pos),
            "within_circle_survivor_pairs_q025_median_q975":interval(pairs)}
    return out
def synthetic():
    records=[(str(i//12),2006+i%3,float(i%4),float(i%5),float(i%7),i%6,int(i%6>2)) for i in range(48)]
    years=[2006,2007,2008];ops=operators(records,years)
    a,b,_=score(ops,[r[6] for r in records])
    for add,expect in [(False,a[0]),(True,b[0])]:
        err=0.
        for g in sorted({r[0] for r in records}):
            tr=[r for r in records if r[0]!=g];te=[r for r in records if r[0]==g]
            err+=base.fit(tr,te,years,add,"age8")
        assert abs(err/len(records)-expect)<1e-12
    o=diagnose(records,years,draws=19,verify=False)
    assert all(r["draws"]==19 for r in o["references"].values())
def run():
    out={"protocol":LOCK,"status":"PENDING","posthoc_reference":True,
         "raw_records_exported":False,"new_causal_effect_claimed":False,
         "molecular_validation":False,"original_conditional_support_stop_preserved":True}
    try:
        subprocess.run(["git","merge-base","--is-ancestor",LOCK,"HEAD"],cwd=base.ROOT,check=True)
        synthetic()
        f=base.official_drum(base.HANDLES["ECH02"]);raw={k:base.pinned(f,k,v) for k,v in base.HASHES.items()}
        info={};rs,years=base.prepare(base.rows(raw["mating_potential.csv"]),base.rows(raw["seedling_demography.csv"]),
          raw["aster_analysis.R"].decode("utf-8-sig"),raw["readme.txt"].decode("utf-8-sig"),info)
        if len(rs)!=1278 or sum(r[5] for r in rs)!=914 or sum(r[6] for r in rs)!=98:
            raise base.Stop("PINNED_DENOMINATOR_CHANGED")
        out.update(diagnose(rs,years));out["source_sha256"]=base.HASHES
        out["status"]="ECH02B_REFERENCE_COMPLETE"
    except Exception as exc:
        out.update(status="ECH02B_STOP",reason=str(exc)[:120] if isinstance(exc,base.Stop) else type(exc).__name__)
    return out
if __name__=="__main__":print(json.dumps(run(),indent=2))
