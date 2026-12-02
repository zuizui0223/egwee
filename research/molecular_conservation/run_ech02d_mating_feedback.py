#!/usr/bin/env python3
"""ECH02D: exact finite exchangeable patch Markov model; illustrative, not fitted."""
import itertools,math,json,subprocess
from collections import Counter
from pathlib import Path
import numpy as np
LOCK="8770fb1915785bbf17e316798331a4acc08e1af3"
ROOT=Path(__file__).resolve().parents[2]
M,C,R,P=4,6,4.,.65
CS=(.15,.5,1.)
DS=(0.,.25,.75,1.)
RHOS=(0.,.2,.5)
TIMES=(0,1,5,10,20)
A=(2,2,2,2)
B=(0,0,4,4)
STATES=list(itertools.combinations_with_replacement(range(C+1),M))
INDEX={s:i for i,s in enumerate(STATES)}
ORDERED=np.asarray(list(itertools.product(range(C+1),repeat=M)),dtype=int)
MAP=np.asarray([INDEX[tuple(sorted(x))] for x in ORDERED],dtype=int)
NSTATE=len(STATES)
S=np.asarray(STATES,dtype=int)
def binomial(n,k,p):
    return math.comb(n,k)*p**k*(1-p)**(n-k)
def bb(n,k,p,rho):
    if rho==0 or p in (0.,1.):return binomial(n,k,p)
    a=p*(1/rho-1);b=(1-p)*(1/rho-1)
    # Rising factorial ratios, n <= C.
    return math.comb(n,k)*math.prod(a+i for i in range(k))*math.prod(b+i for i in range(n-k))/math.prod(a+b+i for i in range(n))
def survival_table(p,rho):
    tab=np.zeros((C+1,C+1))
    for n in range(C+1):
        for k in range(n+1):tab[n,k]=bb(n,k,p,rho)
    assert np.allclose(tab.sum(axis=1),1.,atol=1e-12,rtol=0)
    assert np.allclose(tab@np.arange(C+1),p*np.arange(C+1),atol=1e-12,rtol=0)
    return tab
def local(q,tab):
    # First number of settled slots, then beta-binomial survivorship.
    probs=np.asarray([binomial(C,n,float(q)) for n in range(C+1)])@tab
    assert abs(probs.sum()-1)<1e-12
    assert abs(probs@np.arange(C+1)-C*q*P)<1e-12
    return probs
def supply(x,c):
    x=np.asarray(x)
    return np.where(x>1,x*(1-np.power(1-c,np.maximum(x-1,0))),0.)
def row(x,c,d,tab):
    f=supply(x,c)
    q=-np.expm1(-R*((1-d)*f+d*f.mean())/C)
    ps=np.stack([local(qi,tab) for qi in q])
    probs=np.ones(len(ORDERED))
    for j in range(M):probs*=ps[j,ORDERED[:,j]]
    v=np.bincount(MAP,weights=probs,minlength=NSTATE)
    assert abs(v.sum()-1)<1e-11
    assert abs(v@S.sum(axis=1)-C*P*q.sum())<1e-10
    return v
def kernel(c,d,rho):
    tab=survival_table(P,rho)
    T=np.stack([row(x,c,d,tab) for x in STATES])
    assert np.allclose(T.sum(axis=1),1.,atol=1e-11,rtol=0)
    assert np.all(T>=0)
    assert T[0,0]==1 and np.count_nonzero(T[0])==1
    assert np.all(T[:,0]>0)
    # Lumpability: all source permutations of a representative state.
    x=(0,1,3,5);ref=T[INDEX[x]]
    for y in itertools.permutations(x):
        assert np.allclose(row(y,c,d,tab),ref,atol=1e-12,rtol=0)
    return T
def metrics(c):
    total=S.sum(axis=1)
    occ=(S>0).sum(axis=1)
    mate=(S>=2).sum(axis=1)
    return {"expected_adults":total,"expected_occupied_patches":occ,
            "expected_mate_capable_patches":mate,"expected_mating_enabled_supply":supply(S,c).sum(axis=1),
            "prob_nonextinct":(total>0).astype(float),
            "prob_any_mate_capable_patch":(mate>=1).astype(float),
            "prob_three_mate_capable_patches":(mate>=3).astype(float)}
def trajectories(T,c,x):
    v=np.zeros(NSTATE);v[INDEX[x]]=1.
    out={};features=metrics(c)
    for t in range(max(TIMES)+1):
        if t in TIMES:
            out[str(t)]={k:float(v@z) for k,z in features.items()}
        if t<max(TIMES):v=v@T
    assert abs(v.sum()-1)<1e-10
    return out
def sign(x):
    return "positive" if x>1e-10 else "negative" if x< -1e-10 else "zero"
def verify_local():
    for rho in RHOS:
        tab=survival_table(P,rho)
        assert np.allclose(local(0.,tab),[1.,0.,0.,0.,0.,0.,0.])
        assert np.allclose(local(1.,tab),tab[C])
        assert abs(tab[2,2]-(P*P+rho*P*(1-P)))<1e-12
        assert abs(1-tab[2,0]-(2*P-P*P-rho*P*(1-P)))<1e-12
        for q in (0.,.12,.7,1.):
            assert np.allclose(local(q,survival_table(P,0.)),[binomial(C,k,q*P) for k in range(C+1)],atol=1e-12,rtol=0)
def run_grid():
    verify_local()
    cases=[]
    signs={str(t):{k:Counter() for k in metrics(CS[0])} for t in TIMES}
    for c,d,rho in itertools.product(CS,DS,RHOS):
        T=kernel(c,d,rho);a=trajectories(T,c,A);b=trajectories(T,c,B)
        delta={t:{k:b[t][k]-a[t][k] for k in a[t]} for t in a}
        for t in delta:
            for k,x in delta[t].items():signs[t][k][sign(x)]+=1
        if d==1.:
            if c==1.:
                assert np.max(np.abs(T[INDEX[A]]-T[INDEX[B]]))<1e-12
                assert all(abs(x)<1e-10 for t in TIMES[1:] for x in delta[str(t)].values())
            else:
                assert supply(B,c).sum()>supply(A,c).sum()
                assert all(x>=-1e-10 for t in TIMES[1:] for x in delta[str(t)].values())
        if c==1. and d==0.:
            assert delta["1"]["expected_adults"]<0.
        cases.append({"c":c,"d":d,"rho":rho,"spread":a,"clustered":b,"clustered_minus_spread":delta})
    return {"protocol":LOCK,"status":"ECH02D_EXACT_GRID_COMPLETE","state_count":NSTATE,"ordered_state_count":len(ORDERED),
        "finite_horizon_only":True,"hypothetical_not_fitted":True,"molecular_validation":False,
        "parameters":{"patches":M,"capacity":C,"offspring_pressure_per_enabled_adult":R,"mean_survival":P,
                      "c":CS,"d":DS,"rho":RHOS,"times":TIMES,"spread":A,"clustered":B},
        "sign_counts":{t:{k:dict(v) for k,v in z.items()} for t,z in signs.items()},"cases":cases}
def main():
    subprocess.run(["git","merge-base","--is-ancestor",LOCK,"HEAD"],cwd=ROOT,check=True)
    d=run_grid()
    p=ROOT/"source_receipt/ech02d.json";p.parent.mkdir(exist_ok=True)
    p.write_text(json.dumps(d,indent=2)+"\n")
    print(json.dumps({k:v for k,v in d.items() if k!="cases"},indent=2))
    # Print the compact all-grid horizon summary to CI.
    print("GRID_TABLE")
    for x in d["cases"]:
        t=x["clustered_minus_spread"]["20"];u=x["clustered_minus_spread"]["1"]
        print(json.dumps({"c":x["c"],"d":x["d"],"rho":x["rho"],"t1":u,"t20":t,
              "spread20":x["spread"]["20"],"clustered20":x["clustered"]["20"]}))
if __name__=="__main__":main()
