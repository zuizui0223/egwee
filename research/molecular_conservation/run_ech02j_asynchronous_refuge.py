#!/usr/bin/env python3
"""ECH02J exact two-block environmental refuge first-passage test."""
import itertools,json,math,subprocess
from pathlib import Path
from collections import Counter
import numpy as np
import run_ech02d_mating_feedback as b

LOCK="16831335f10b78a5f2fd5a23c7480206fbb14003"
BETAS=(.1,1.);CS=(.5,1.);DS=(.25,.75);RHOS=(0.,.5)
SS=(-1.,0.,1.);RS=(0.,.5,.9);TIMES=(1,5,10,20)
EPS=1e-10; PAIRS=np.array(list(itertools.combinations_with_replacement(range(7),2)))
X=np.array([tuple(a)+tuple(z) for a in PAIRS for z in PAIRS])
IX={tuple(x):i for i,x in enumerate(X)};N=len(X);J=np.arange(7)
TOTAL=X.sum(1); B=(X>=2).sum(1);HIGH=B>=3;LOW=B<=1;ZERO=B==0
H=IX[2,2,2,2];L=IX[0,1,1,6]
PROFS=np.array([[.45,.45,.45,.45],[.45,.45,.85,.85],[.85,.85,.45,.45],[.85,.85,.85,.85]])
RIGHT=np.array([-1,1,-1,1]);LEFT=np.array([-1,-1,1,1])
NAMES=("nonextinct","high_function","adults","functional_patches","loss","recovery","zero")
G=np.column_stack((TOTAL>0,HIGH,TOTAL,B,LOW,HIGH,ZERO)).astype(float)
def Wmat(beta,d):
    h=beta*np.full((4,4),.25)
    h[:2,:2]+=(1-beta)/2;h[2:,2:]+=(1-beta)/2
    W=(1-d)*np.eye(4)+d*h
    assert np.allclose(W.sum(0),1) and np.all(W>=0)
    assert np.allclose(W[:2,2:].sum(0),d*beta/2)
    return W
def local_pmf(x,W,c,rho,p):
    f=b.supply(x,c);q=-np.expm1(-b.R*(f@W.T)/b.C)
    z=q[...,None]
    settled=np.asarray([math.comb(6,k) for k in J])*z**J*(1-z)**(6-J)
    local=np.stack([settled[...,i,:]@b.survival_table(float(p[i]),rho) for i in range(4)],axis=-2)
    assert np.allclose(local.sum(-1),1,atol=1e-12,rtol=0)
    assert np.allclose(local@J,6*q*p,atol=1e-12,rtol=0)
    return local,q
def pairdist(a,z):
    u,v=PAIRS.T
    y=a[...,u]*z[...,v]+(u!=v)*a[...,v]*z[...,u]
    return y
def sorted_row(local):
    a=pairdist(local[...,0,:],local[...,1,:])
    z=pairdist(local[...,2,:],local[...,3,:])
    return (a[..., :,None]*z[...,None,:]).reshape(*a.shape[:-1],N)
def kernel(beta,c,d,rho,p):
    W=Wmat(beta,d);local,q=local_pmf(X,W,c,rho,p)
    T=sorted_row(local)
    assert np.allclose(T.sum(1),1,atol=1e-11,rtol=0)
    assert np.all(T>=0) and np.all(T[:,0]>0) and np.all(T[ZERO,0]==1.)
    assert np.allclose(T@TOTAL,6*(q@p),atol=EPS,rtol=0)
    # Validate aggregation against all ordered destination states; verify source permutations.
    for v in [(0,1,1,6),(1,3,2,4),(2,2,2,2)]:
        a=IX[v];row=T[a]
        for z in set(itertools.product(set(itertools.permutations(v[:2])),set(itertools.permutations(v[2:])))):
            src=np.array(z[0]+z[1])
            l,_=local_pmf(src,W,c,rho,p)
            prob=np.ones(len(b.ORDERED))
            for i in range(4):prob*=l[i,b.ORDERED[:,i]]
            ix=[IX[tuple(sorted(x[:2]))+tuple(sorted(x[2:]))] for x in b.ORDERED]
            assert np.allclose(np.bincount(ix,weights=prob,minlength=N),row,atol=1e-12,rtol=0)
    return T
def environment(s,r):
    pi=np.array([(1+s)/4,(1-s)/4,(1-s)/4,(1+s)/4])
    Q=r*np.eye(4)+(1-r)*np.tile(pi,(4,1))
    assert np.allclose(Q.sum(1),1) and np.allclose(pi@Q,pi)
    for x in (LEFT,RIGHT):
        assert abs(pi@x)<EPS and abs((pi*x)@Q@x-r)<EPS
        assert abs(pi@(.65+.2*x)-.65)<EPS and abs(pi@((.2*x)**2)-.04)<EPS
        assert np.allclose(Q@(x>0),(1-r)/2+r*(x>0))
    assert abs(pi@(LEFT*RIGHT)-s)<EPS
    return pi,Q
def boundary(v):
    v[...,4]=np.where(LOW,1.,v[...,4])
    v[...,5]=np.where(HIGH,1.,np.where(ZERO,0.,v[...,5]))
    v[...,6]=np.where(ZERO,1.,np.where(HIGH,0.,v[...,6]))
    return v
def check(v,old):
    assert np.min(v)>=-EPS and np.max(v[...,0:2])<=1+EPS
    assert np.max(v[...,4:])<=1+EPS and np.max(v[...,5]+v[...,6])<=1+EPS
    assert np.min(v[...,4:]-old[...,4:])>=-EPS
def values(Ts,s,r):
    pi,Q=environment(s,r)
    # Use only stationary-supported regimes; Q never leaves support.
    ix=np.flatnonzero(pi>0);pi=pi[ix];Q=Q[np.ix_(ix,ix)]
    v=np.stack([G]*len(ix));out={}
    for t in range(1,21):
        old=v;mix=np.einsum("ij,jsk->isk",Q,v)
        v=boundary(np.stack([Ts[k]@mix[j] for j,k in enumerate(ix)]))
        check(v,old)
        if t in TIMES:out[t]=v.copy()
    if r==0:
        T=sum(pi[j]*Ts[k] for j,k in enumerate(ix));v=G.copy()
        for t in range(1,21):
            old=v;v=boundary(T@v);check(v,old)
            if t in TIMES:assert np.allclose(np.einsum("i,isk->sk",pi,out[t]),v,atol=EPS,rtol=0)
    return pi,ix,out
def pack(pi,ix,V):
    weights={"stationary":pi,"initial_low":2*pi*(RIGHT[ix]<0),"initial_high":2*pi*(RIGHT[ix]>0)}
    assert all(abs(w.sum()-1)<EPS for w in weights.values())
    trace={}
    for t,v in V.items():
        z={}
        for name,j,fields in (("H",H,NAMES[:5]),("L",L,NAMES[:4]+NAMES[5:])):
            a={k:{label:float(w@v[:,j,NAMES.index(k)]) for label,w in weights.items()} for k in fields}
            if name=="L":
                a["unresolved"]={k:1-a["recovery"][k]-a["zero"][k] for k in weights}
                assert min(a["unresolved"].values())>=-EPS
            z[name]=a
        trace[str(t)]=z
    return trace
def effects(a,z):
    out={}
    for start in ("H","L"):
        out[start]={}
        for metric in a[start]:
            out[start][metric]={k:{"baseline":a[start][metric][k],"exposed":z[start][metric][k],
              "delta":z[start][metric][k]-a[start][metric][k]} for k in a[start][metric]}
    return out
def benchmark(lookup):
    # Archived I contrast: verify stationary levels and conditional differences.
    old=json.loads((b.ROOT/"research/molecular_conservation/ECH02I_EXECUTED_TEMPORAL_ENVIRONMENT_20261205.json").read_text())
    checks=0
    keys={"loss":("H","loss"),"recovery":("L","recovery"),"zero_before_recovery":("L","zero"),
          "unresolved":("L","unresolved"),"high_start_nonextinct":("H","nonextinct"),"low_start_nonextinct":("L","nonextinct")}
    for row in old["primary_contrasts_at20"]:
        c,d,rho,r=[row[k] for k in ("c","d","rho","r")]
        a=lookup[1.,c,d,rho,1.,0.]["20"];z=lookup[1.,c,d,rho,1.,r]["20"]
        for k,(start,m) in keys.items():
            aa,zz=a[start][m],z[start][m];ref=row["at20"][k]
            vals={"baseline":aa["stationary"],"exposed":zz["stationary"],
                  "delta":zz["stationary"]-aa["stationary"],
                  "initial_low_delta":zz["initial_low"]-aa["initial_low"],
                  "initial_high_delta":zz["initial_high"]-aa["initial_high"]}
            for label,v in vals.items():assert abs(v-ref[label])<EPS,(k,label,v,ref[label]);checks+=1
    assert checks==480
    return checks
def run():
    cells=[];lookup={};one_step_checks=0
    for beta,c,d,rho in itertools.product(BETAS,CS,DS,RHOS):
        Ts=[kernel(beta,c,d,rho,p) for p in PROFS]
        for s,r in itertools.product(SS,RS):
            pi,ix,V=values(Ts,s,r);trace=pack(pi,ix,V)
            key=(beta,c,d,rho,s,r);lookup[key]=trace
            cells.append(dict(zip(("beta","c","d","rho","s","r"),key))|{"trace":trace})
        for r in RS:
            a=lookup[beta,c,d,rho,-1.,r]["1"]["L"]["recovery"]["initial_low"]
            z=lookup[beta,c,d,rho,1.,r]["1"]["L"]["recovery"]["initial_low"]
            assert a>=z-EPS;one_step_checks+=1
    prior_checks=benchmark(lookup)
    contrasts=[];persistence=[]
    for beta,c,d,rho,r in itertools.product(BETAS,CS,DS,RHOS,RS):
        for s in (-1.,0.):
            a=lookup[beta,c,d,rho,1.,r];z=lookup[beta,c,d,rho,s,r]
            contrasts.append({"beta":beta,"c":c,"d":d,"rho":rho,"r":r,"s":s,
                              "at20":effects(a["20"],z["20"])})
    for beta,c,d,rho,s,r in itertools.product(BETAS,CS,DS,RHOS,SS,RS[1:]):
        a=lookup[beta,c,d,rho,s,0.];z=lookup[beta,c,d,rho,s,r]
        persistence.append({"beta":beta,"c":c,"d":d,"rho":rho,"s":s,"r":r,"at20":effects(a["20"],z["20"])})
    primary=[z for z in contrasts if z["r"]==.9 and z["s"]==-1.]
    def counts(v):
        return dict(Counter("positive" if x>EPS else "negative" if x< -EPS else "zero" for x in v))
    summary={}
    for field in ("initial_low","initial_high","stationary"):
        v=[x["at20"]["L"]["recovery"][field]["delta"] for x in primary]
        summary[field]={"sign_counts":counts(v),"min":min(v),"max":max(v),"mean":float(np.mean(v))}
    did=[]
    for c,d,rho in itertools.product(CS,DS,RHOS):
        def get(beta,s,initial):return lookup[beta,c,d,rho,s,.9]["20"]["L"]["recovery"][initial]
        a=get(.1,-1.,"initial_low")-get(.1,1.,"initial_low")
        z=get(1.,-1.,"initial_low")-get(1.,1.,"initial_low")
        did.append({"c":c,"d":d,"rho":rho,"weak_crossblock_effect":a,"unrestricted_effect":z,"difference_in_differences":z-a,
                    "weak_anti_recovery":get(.1,-1.,"initial_low"),"unrestricted_anti_recovery":get(1.,-1.,"initial_low"),
                    "weak_sync_recovery":get(.1,1.,"initial_low"),"unrestricted_sync_recovery":get(1.,1.,"initial_low")})
    pr={}
    for s in SS:
        r=[x for x in persistence if x["s"]==s and x["r"]==.9]
        pr[str(s)]={k:counts([x["at20"]["L"]["recovery"][k]["delta"] for x in r]) for k in ("initial_low","initial_high","stationary")}
    assert len(cells)==144 and len(contrasts)==96 and len(persistence)==96 and len(primary)==16 and len(did)==8
    return {"protocol":LOCK,"status":"ECH02J_ASYNCHRONOUS_REFUGE_COMPLETE","hypothetical_not_fitted":True,
      "independent_field_validation":False,"molecular_validation":False,"finite_horizon_only":True,
      "demographic_states":N,"augmented_states":4*N,"cells_count":len(cells),"synchrony_contrasts_count":len(contrasts),
      "persistence_contrasts_count":len(persistence),"archived_I_value_checks":prior_checks,
      "one_step_source_low_order_checks":one_step_checks,"primary_recovery_summary":summary,
      "primary_contrasts":primary,"crossblock_difference_in_differences":did,
      "difference_in_differences_signs":counts([x["difference_in_differences"] for x in did]),
      "persistence_signs_at_r09":pr,"cells":cells,"synchrony_contrasts":contrasts,"persistence_contrasts":persistence}
def main():
    subprocess.run(["git","merge-base","--is-ancestor",LOCK,"HEAD"],cwd=b.ROOT,check=True)
    d=run();p=b.ROOT/"source_receipt/ech02j.json";p.parent.mkdir(exist_ok=True)
    p.write_text(json.dumps(d,indent=2)+"\n")
    summary={k:v for k,v in d.items() if k not in ("cells","synchrony_contrasts","persistence_contrasts","primary_contrasts")}
    summary["primary_rows"]=[{k:x[k] for k in ("beta","c","d","rho")}|{
        "recovery":x["at20"]["L"]["recovery"],"zero":x["at20"]["L"]["zero"],
        "nonextinct_L":x["at20"]["L"]["nonextinct"],"loss":x["at20"]["H"]["loss"]} for x in d["primary_contrasts"]]
    print(json.dumps(summary,indent=2))
if __name__=="__main__":main()
