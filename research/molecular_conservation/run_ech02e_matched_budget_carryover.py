#!/usr/bin/env python3
"""ECH02E: exact matched survivor-budget factorial in the frozen ECH02D chain."""
import json, math, itertools, subprocess
from collections import Counter
import numpy as np
import run_ech02d_mating_feedback as b

LOCK="86984936725e199c35ed11df6773e5198d87e1a7"
BUDGETS=(8,16)
PRIMARY="prob_nonextinct"
ENDPOINTS=(PRIMARY,"expected_mating_enabled_supply","prob_three_mate_capable_patches")
MULT=np.bincount(b.MAP,minlength=b.NSTATE).astype(float)
TOTAL=b.S.sum(axis=1)
PAIRS=np.sum(b.S*(b.S-1)//2,axis=1)
def initial(K,rho):
    p=K/(b.M*b.C)
    local=np.asarray([b.bb(b.C,j,p,rho) for j in range(b.C+1)])
    w=MULT*np.prod(local[b.S],axis=1)*(TOTAL==K)
    z=float(w.sum())
    assert z>0.
    v=w/z
    assert abs(v.sum()-1)<1e-12 and abs(v@TOTAL-K)<1e-12
    # Independently aggregate ordered configurations to verify multiplicities.
    raw=np.prod(local[b.ORDERED],axis=1)*(b.ORDERED.sum(axis=1)==K)
    ordered=np.bincount(b.MAP,weights=raw,minlength=b.NSTATE)/z
    assert np.allclose(ordered,v,atol=1e-12,rtol=0)
    if rho==0.:
        h=np.asarray([MULT[i]*math.prod(math.comb(b.C,int(x)) for x in s)/math.comb(b.M*b.C,K) if sum(s)==K else 0. for i,s in enumerate(b.STATES)])
        assert np.allclose(v,h,atol=1e-12,rtol=0)
    return v,z
def traces(T,V,c):
    features=b.metrics(c)
    out={}
    v=V.copy()
    for t in range(max(b.TIMES)+1):
        if t in b.TIMES:
            out[str(t)]={k:(v@z).tolist() for k,z in features.items()}
        if t<max(b.TIMES):v=v@T
    assert np.allclose(v.sum(axis=1),1.,atol=1e-10,rtol=0)
    return out
def get_cell(trace,i):
    return {t:{k:float(a[i]) for k,a in z.items()} for t,z in trace.items()}
def summarize_signs(x,key):
    return dict(Counter(b.sign(r[key]) for r in x))
def scale(x):
    return "positive_gt_1pp" if x>.01 else "negative_lt_minus_1pp" if x<-.01 else "abs_le_1pp"
def run():
    b.verify_local()
    old=json.loads((b.ROOT/"research/molecular_conservation/ECH02D_EXECUTED_MATING_FEEDBACK_20261202.json").read_text())
    reference={(r["c"],r["d"],r["rho"]):r for r in old["grid_t1_t20_aggregate"]}
    assert len(reference)==36
    initials=[]; V=[]
    for K,r in itertools.product(BUDGETS,b.RHOS):
        v,z=initial(K,r);V.append(v)
        initials.append({"K":K,"rho_i":r,"p0":K/(b.M*b.C),
            "conditioning_probability":z,"mass":float(v.sum()),
            "expected_total":float(v@TOTAL),
            "expected_occupied":float(v@(b.S>0).sum(axis=1)),
            "expected_mate_capable":float(v@(b.S>=2).sum(axis=1)),
            "expected_pairs":float(v@PAIRS),
            "mating_supply_by_c":[{"c":c,"expected_f":float(v@b.metrics(c)["expected_mating_enabled_supply"])} for c in b.CS]})
    V=np.stack(V)
    cells=[];lookup={};checks=0
    a=np.eye(b.NSTATE)[b.INDEX[b.A]];z=np.eye(b.NSTATE)[b.INDEX[b.B]]
    for c,d,rf in itertools.product(b.CS,b.DS,b.RHOS):
        T=b.kernel(c,d,rf)
        # Original D verification, no changes to upstream kernel.
        tr=traces(T,np.stack([a,z]),c)
        for i,k in enumerate(("spread20","clustered20")):
            for metric,value in reference[c,d,rf][k].items():
                assert abs(tr["20"][metric][i]-value)<1e-10
                checks+=1
        if d==1.:
            fs=b.supply(b.S,c).sum(axis=1)
            order=np.argsort(fs)
            for i,j in zip(order[:-1],order[1:]):
                if abs(fs[i]-fs[j])<1e-12:
                    assert np.max(np.abs(T[i]-T[j]))<1e-11
        tr=traces(T,V,c)
        for i,init in enumerate(initials):
            K,ri=init["K"],init["rho_i"]
            cell=dict(K=K,c=c,d=d,rho_i=ri,rho_f=rf,trace=get_cell(tr,i))
            assert abs(cell["trace"]["0"]["expected_adults"]-K)<1e-12
            assert abs(cell["trace"]["0"]["expected_mating_enabled_supply"]-next(x["expected_f"] for x in init["mating_supply_by_c"] if x["c"]==c))<1e-12
            cells.append(cell);lookup[K,c,d,ri,rf]=cell["trace"]
    assert len(cells)==len(lookup)==216
    contrasts=[];carry=[]
    for K,c,d,ri,rf in itertools.product(BUDGETS,b.CS,b.DS,b.RHOS[1:],b.RHOS):
        va=lookup[K,c,d,ri,rf];v0=lookup[K,c,d,0.,rf]
        deltas={t:{k:va[t][k]-v0[t][k] for k in va[t]} for t in ("1","20")}
        carry.append(dict(K=K,c=c,d=d,rho_i=ri,rho_f=rf,delta=deltas,
            baseline_survival20=v0["20"][PRIMARY],exposed_survival20=va["20"][PRIMARY]))
        if rf==0.:continue
        y00=lookup[K,c,d,0.,0.]["20"];yi0=lookup[K,c,d,ri,0.]["20"]
        y0f=v0["20"];yif=va["20"]
        decomp={}
        for k in y00:
            A=yi0[k]-y00[k];B=y0f[k]-y00[k]
            I=yif[k]-yi0[k]-y0f[k]+y00[k];total=yif[k]-y00[k]
            assert abs(A+B+I-total)<1e-12
            decomp[k]=dict(baseline=y00[k],initial_only=A,renewal_only=B,interaction=I,total=total,initial_at_fixed_future=yif[k]-y0f[k])
        contrasts.append(dict(K=K,c=c,d=d,rho_i=ri,rho_f=rf,decomposition=decomp))
    assert len(contrasts)==96 and len(carry)==144
    groups={}
    for K in BUDGETS:
        zz=[x for x in carry if x["K"]==K]
        for rf in b.RHOS:
            cc=[r for r in zz if r["rho_f"]==rf]
            groups[f"K{K}_future{rf}"]={
                "n":len(cc),
                "survival20_signs":dict(Counter(b.sign(x["delta"]["20"][PRIMARY]) for x in cc)),
                "survival20_scale":dict(Counter(scale(x["delta"]["20"][PRIMARY]) for x in cc)),
                "one_generation_tradeoff_n":sum(x["delta"]["1"]["expected_occupied_patches"]< -1e-10 and x["delta"]["1"]["expected_mating_enabled_supply"]>1e-10 for x in cc)}
    signs={t:{k:dict(Counter(b.sign(x["delta"][t][k]) for x in carry)) for k in carry[0]["delta"][t]} for t in ("1","20")}
    decomp_signs={k:{a:dict(Counter(b.sign(x["decomposition"][k][a]) for x in contrasts)) for a in ("initial_only","renewal_only","interaction","total","initial_at_fixed_future")} for k in ENDPOINTS}
    # Fixed summary slices: strongest initial exposure .5; same repeated-risk .5;
    # includes every budget, c, d, not just favorable examples.
    selected=[]
    for x in contrasts:
        if x["rho_i"]==.5 and x["rho_f"]==.5:
            k=x["decomposition"][PRIMARY]
            selected.append({a:x[a] for a in ("K","c","d")}|{"nonextinct":k})
    initial_only=[x for x in carry if x["rho_f"]==0.]
    pos=max(initial_only,key=lambda x:x["delta"]["20"][PRIMARY])
    neg=min(initial_only,key=lambda x:x["delta"]["20"][PRIMARY])
    return {"protocol":LOCK,"status":"ECH02E_EXACT_FACTORIAL_COMPLETE",
            "hypothetical_not_fitted":True,"finite_horizon_only":True,"molecular_validation":False,
            "state_count":b.NSTATE,"upstream_D_metric_checks":checks,
            "cell_count":len(cells),"carryover_contrast_count":len(carry),"factorial_contrast_count":len(contrasts),
            "initial_distributions":initials,"carryover_sign_counts":signs,
            "carryover_groups":groups,"factorial_sign_counts":decomp_signs,
            "fixed_rho05_slice":selected,
            "initial_only_extrema_descriptive":{"largest":pos,"smallest":neg},
            "cells":cells,"carryover":carry,"factorial":contrasts}
def main():
    subprocess.run(["git","merge-base","--is-ancestor",LOCK,"HEAD"],cwd=b.ROOT,check=True)
    d=run()
    p=b.ROOT/"source_receipt/ech02e.json";p.parent.mkdir(exist_ok=True)
    p.write_text(json.dumps(d,indent=2)+"\n")
    print(json.dumps({k:v for k,v in d.items() if k not in ("cells","carryover","factorial")},indent=2))
    print("FACTORIAL_PRIMARY_TABLE")
    for x in d["factorial"]:
        print(json.dumps({k:x[k] for k in ("K","c","d","rho_i","rho_f")}|{"nonextinct":x["decomposition"][PRIMARY]}))
if __name__=="__main__":main()
