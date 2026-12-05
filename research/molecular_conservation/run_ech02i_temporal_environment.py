#!/usr/bin/env python3
"""ECH02I: exact two-regime temporal environment, competing first passages."""
import itertools,json,math,subprocess
from collections import Counter
import numpy as np
import run_ech02d_mating_feedback as b

LOCK="c0d032a99f567f4ea4395302e8cbfcf65a25bce2"
CS=(.5,1.); DS=(.25,.75); RHOS=(0.,.5); RS=(0.,.5,.9)
TIMES=(1,5,10,20); PROBS=(.45,.85); EPS=1e-10
H=(2,2,2,2); L=(0,1,1,6); HI=b.INDEX[H]; LI=b.INDEX[L]
N=b.NSTATE; J=np.arange(b.C+1); TOTAL=b.S.sum(axis=1); B=(b.S>=2).sum(axis=1)
HIGH=B>=3; LOW=B<=1; ZERO=B==0; MIDDLE=~(HIGH|ZERO)
NAMES=("prob_nonextinct","prob_high_function","expected_adults","expected_functional_patches","loss_first_hit","recovery_first_hit","zero_before_recovery")
G=np.column_stack((TOTAL>0,HIGH,TOTAL,B,LOW,HIGH,ZERO)).astype(float)
def kernel(c,d,rho,p):
    f=b.supply(b.S,c);q=-np.expm1(-b.R*((1-d)*f+d*f.mean(axis=1,keepdims=True))/b.C)
    tab=b.survival_table(p,rho)
    z=q[:,:,None];pmf=np.array([math.comb(b.C,int(k)) for k in J])*z**J*(1-z)**(b.C-J)
    local=pmf@tab
    assert np.allclose(local.sum(axis=2),1,atol=1e-12,rtol=0)
    assert np.allclose(local@J,b.C*p*q,atol=1e-12,rtol=0)
    ordered=np.ones((N,len(b.ORDERED)))
    for i in range(b.M):ordered*=local[:,i,b.ORDERED[:,i]]
    T=np.stack([np.bincount(b.MAP,weights=v,minlength=N) for v in ordered])
    assert np.allclose(T.sum(axis=1),1,atol=1e-11,rtol=0)
    assert np.all(T>=0) and np.all(T[:,0]>0)
    assert np.all(T[ZERO,0]==1.) and T[0,0]==1.
    assert np.allclose(T@TOTAL,b.C*p*q.sum(axis=1),atol=EPS,rtol=0)
    return T
def env(r):
    s=(1+r)/2;Q=np.array([[s,1-s],[1-s,s]])
    assert np.allclose(Q.sum(1),1) and np.allclose(np.array([.5,.5])@Q,[.5,.5])
    assert abs(np.array([-.5,.5])@Q@np.array([-1.,1.])-r)<1e-14
    return Q
def boundary(v):
    # Absorbing target for loss; competing target and zero for recovery.
    v[...,4]=np.where(LOW,1.,v[...,4])
    v[...,5]=np.where(HIGH,1.,np.where(ZERO,0.,v[...,5]))
    v[...,6]=np.where(ZERO,1.,np.where(HIGH,0.,v[...,6]))
    return v
def check(v,old):
    assert np.all(v>=-EPS)
    assert np.max(v[...,0:2])<=1+EPS
    assert np.max(v[...,2])<=24+EPS and np.max(v[...,3])<=4+EPS
    assert np.max(v[...,4:])<=1+EPS
    assert np.max(v[...,5]+v[...,6])<=1+EPS
    assert np.min(v[...,4:]-old[...,4:])>=-EPS
def values(Ts,r,explicit=False):
    Q=env(r);v=np.stack([G,G]);out={}
    if explicit:
        # Ordering is (current environment, sorted demographic state).
        T=np.block([[Q[i,j]*Ts[i] for j in range(2)] for i in range(2)])
        assert np.allclose(T.sum(1),1,atol=1e-11,rtol=0)
    for t in range(1,21):
        old=v
        mix=np.einsum("ij,jsk->isk",Q,v)
        v=boundary(np.stack([Ts[i]@mix[i] for i in range(2)]))
        if explicit:
            direct=boundary((T@old.reshape(2*N,len(NAMES))).reshape(2,N,len(NAMES)))
            assert np.allclose(v,direct,atol=EPS,rtol=0)
        check(v,old)
        if t in TIMES:out[t]=v.copy()
    return out
def iid_values(T):
    v=G.copy();out={}
    for t in range(1,21):
        old=v;v=boundary(T@v);check(v,old)
        if t in TIMES:out[t]=v.copy()
    return out
def pack(V):
    out={}
    for t in TIMES:
        def record(i,keys):
            a=V[t][:,i,:];z={}
            for key in keys:
                j=NAMES.index(key)
                z[key]={"initial_low":float(a[0,j]),"initial_high":float(a[1,j]),"stationary":float(a[:,j].mean())}
            return z
        h=record(HI,NAMES[:5]);l=record(LI,NAMES[:4]+NAMES[5:])
        l["recovery_unresolved"]={k:1-l["recovery_first_hit"][k]-l["zero_before_recovery"][k] for k in ("initial_low","initial_high","stationary")}
        assert min(l["recovery_unresolved"].values())>=-EPS
        out[str(t)]={"high_start":h,"low_start":l}
    return out
def sg(x):return 1 if x>EPS else -1 if x< -EPS else 0
def classification(a,b):
    x,y=sg(a),sg(b)
    if x==1 and y==-1:return "joint_adverse"
    if x==-1 and y==1:return "joint_beneficial"
    if x==0 or y==0:return "tie_or_one_zero"
    return "same_direction"
def contrast(ref,new,t):
    a=ref[str(t)];z=new[str(t)]
    def d(start,name):
        base=a[start][name];v=z[start][name]
        low=v["initial_low"]-base["initial_low"];high=v["initial_high"]-base["initial_high"]
        delta=v["stationary"]-base["stationary"]
        assert abs(delta-(low+high)/2)<EPS
        return {"baseline":base["stationary"],"exposed":v["stationary"],"delta":delta,
          "initial_low_delta":low,"initial_high_delta":high,"low_contribution":low/2,"high_contribution":high/2}
    loss=d("high_start","loss_first_hit");rec=d("low_start","recovery_first_hit")
    return {"loss":loss,"recovery":rec,"zero_before_recovery":d("low_start","zero_before_recovery"),
        "unresolved":d("low_start","recovery_unresolved"),
        "high_start_nonextinct":d("high_start","prob_nonextinct"),"low_start_nonextinct":d("low_start","prob_nonextinct"),
        "classification":classification(loss["delta"],rec["delta"])}
def run():
    ref=json.loads((b.ROOT/"research/molecular_conservation/ECH02D_EXECUTED_MATING_FEEDBACK_20261202.json").read_text())
    lookup={(x["c"],x["d"],x["rho"]):x for x in ref["grid_t1_t20_aggregate"]}
    cells=[];contrasts=[];iid_checks=0;constant_checks=0;archived=0;environment_runs=[]
    for r in RS:
        Q=env(r);z={}
        for t in (5,20):
            v=np.array([.5,0.])
            for _ in range(t-1):v=(v@Q)*np.array([1.,0.])
            prob=.5*((1+r)/2)**(t-1)
            assert abs(v[0]-prob)<1e-14
            z[str(t)]=prob
        environment_runs.append({"r":r,"stay_probability":float(Q[0,0]),"mean_run_length":float(1/Q[0,1]),"prob_all_low_or_all_high_each":z})
    for c,d,rho in itertools.product(CS,DS,RHOS):
        T0=kernel(c,d,rho,.65);old=b.kernel(c,d,rho)
        assert np.allclose(T0,old,atol=1e-12,rtol=0)
        v0=iid_values(T0)
        for r in RS:
            v=values((T0,T0),r)
            for t in TIMES:
                assert np.allclose(v[t],np.stack([v0[t],v0[t]]),atol=EPS,rtol=0)
                constant_checks+=1
        # Archived spread-state generation-20 endpoint values, using the exact
        # constant-environment kernel and original endpoint definitions.
        feats=b.metrics(c)
        v=np.stack(list(feats.values()),axis=1)
        for _ in range(20):v=T0@v
        for j,k in enumerate(feats):
            assert abs(v[HI,j]-lookup[c,d,rho]["spread20"][k])<EPS
            archived+=1
        Ts=tuple(kernel(c,d,rho,p) for p in PROBS)
        iid=iid_values((Ts[0]+Ts[1])/2)
        local={}
        for r in RS:
            V=values(Ts,r,explicit=(c,d,rho)==(.5,.25,0.) and r==.9)
            if r==0:
                for t in TIMES:
                    assert np.allclose(V[t].mean(axis=0),iid[t],atol=EPS,rtol=0)
                    iid_checks+=1
            local[r]=pack(V)
            cells.append({"c":c,"d":d,"rho":rho,"r":r,"trace":local[r]})
        for r in RS[1:]:
            contrasts.append({"c":c,"d":d,"rho":rho,"r":r,
                              "by_horizon":{str(t):contrast(local[0.],local[r],t) for t in TIMES}})
    assert len(cells)==24 and len(contrasts)==16 and archived==56
    counts={str(r):dict(Counter(x["by_horizon"]["20"]["classification"] for x in contrasts if x["r"]==r)) for r in RS[1:]}
    return {"protocol":LOCK,"status":"ECH02I_TEMPORAL_ENVIRONMENT_COMPLETE",
      "hypothetical_not_fitted":True,"molecular_validation":False,"independent_field_validation":False,
      "finite_horizon_only":True,"environment_marginal_mean":.65,"environment_regime_means":list(PROBS),
      "environment_run_diagnostics":environment_runs,"sorted_states":N,"augmented_states":2*N,
      "cell_count":len(cells),"contrast_count":len(contrasts),"iid_recursion_checks":iid_checks,
      "constant_environment_checks":constant_checks,"archived_D_values_reproduced":archived,
      "primary_horizon":20,"high_start":list(H),"low_start":list(L),
      "classification_counts_at20":counts,"cells":cells,"contrasts":contrasts}
def main():
    subprocess.run(["git","merge-base","--is-ancestor",LOCK,"HEAD"],cwd=b.ROOT,check=True)
    d=run();p=b.ROOT/"source_receipt/ech02i.json";p.parent.mkdir(exist_ok=True)
    p.write_text(json.dumps(d,indent=2)+"\n")
    print(json.dumps({k:v for k,v in d.items() if k not in ("cells","contrasts")},indent=2))
    print("PRIMARY_CONTRAST_TABLE")
    for x in d["contrasts"]:
        print(json.dumps({k:x[k] for k in ("c","d","rho","r")}|{"at20":x["by_horizon"]["20"]}))
if __name__=="__main__":main()
