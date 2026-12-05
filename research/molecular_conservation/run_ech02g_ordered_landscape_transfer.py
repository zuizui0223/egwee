#!/usr/bin/env python3
"""ECH02G: fixed ordered landscape stress test, not fitted."""
import itertools,json,math,subprocess
from collections import Counter,defaultdict
import numpy as np
import run_ech02d_mating_feedback as b
import run_ech02e_matched_budget_carryover as e
LOCK="93eac287f76a6071083b77a410d834c1d90db5bd"
EPS=1e-10
CS=b.CS;DS=(.25,.75);RHOS=(0.,.5);BUDGETS=(8,16)
X=b.ORDERED; N=len(X);TOTAL=X.sum(axis=1);J=np.arange(b.C+1)
IX={tuple(x):i for i,x in enumerate(X)}
PROFILES={"homogeneous":np.full(4,.65),"blocked":np.array([.45,.45,.85,.85]),"alternating":np.array([.45,.85,.45,.85])}
FEATS=("next_adults","next_nonextinct","total_f","local_pairs","occupied","homogeneous_p_next_adults")
ENDPOINTS=("prob_nonextinct","expected_mating_enabled_supply","prob_three_mate_capable_patches")
def graph(mid):
    H=np.zeros((4,4))
    for i,w in enumerate((.25,mid,.25)):H[i,i+1]=H[i+1,i]=w
    H+=np.diag(1-H.sum(axis=0))
    assert np.all(H>=0) and np.allclose(H.sum(axis=0),1,atol=1e-14,rtol=0)
    return H
GRAPHS={"path":graph(.25),"bottleneck":graph(.025)}
def kernel(c,d,rho,H,p):
    W=(1-d)*np.eye(4)+d*H
    f=b.supply(X,c)
    lam=b.R*(f@W.T)
    q=-np.expm1(-lam/b.C)
    local=[]
    for j in range(4):
        z=q[:,j,None]
        settled=np.asarray([math.comb(b.C,k) for k in J])*z**J*(1-z)**(b.C-J)
        tab=b.survival_table(float(p[j]),rho)
        ps=settled@tab
        assert np.allclose(ps.sum(1),1,atol=1e-12,rtol=0)
        assert np.allclose(ps@J,b.C*p[j]*q[:,j],atol=1e-12,rtol=0)
        local.append(ps)
    T=local[0][:,X[:,0]].copy(order="C")
    for j in range(1,4):T*=local[j][:,X[:,j]]
    assert np.allclose(T.sum(1),1,atol=1e-11,rtol=0)
    assert np.all(T>=0) and T[0,0]==1 and np.count_nonzero(T[0])==1 and np.all(T[:,0]>0)
    mean=b.C*(q@p)
    assert np.allclose(T@TOTAL,mean,atol=1e-10,rtol=0)
    return T,W,f,lam,q,mean
def values(T,c):
    m=b.metrics(c)
    keys=list(m);g=np.stack([v[b.MAP] for v in m.values()],axis=1)
    out={}
    for t in range(1,21):
        g=T@g
        if t in (1,5,20):out[t]={k:g[:,j].copy() for j,k in enumerate(keys)}
    return out
def edges():
    a=[];z=[];i=[];j=[]
    for idx,x in enumerate(X):
        if TOTAL[idx] not in BUDGETS:continue
        for donor,rec in itertools.permutations(range(4),2):
            if 1<=x[donor]<=x[rec]<b.C:
                y=x.copy();y[donor]-=1;y[rec]+=1
                a.append(idx);z.append(IX[tuple(y)]);i.append(donor);j.append(rec)
    out=tuple(np.asarray(v) for v in (a,z,i,j))
    assert len(out[0])==1104
    assert all(np.sum(TOTAL[out[0]]==K)==552 for K in BUDGETS)
    assert np.all(TOTAL[out[0]]==TOTAL[out[1]])
    return out
def init(K,rho):
    p=K/(b.M*b.C);pmf=np.array([b.bb(b.C,int(k),p,rho) for k in J])
    v=np.prod(pmf[X],axis=1)*(TOTAL==K);v/=v.sum()
    old,_=e.initial(K,rho)
    assert np.allclose(np.bincount(b.MAP,weights=v,minlength=b.NSTATE),old,atol=1e-12,rtol=0)
    return v
def sign(v):return np.where(v>EPS,1,np.where(v< -EPS,-1,0))
def diagnostic(truth,feat,mask):
    yt=sign(truth[mask]);out={"eligible":int(mask.sum()),"rules":{}}
    for name in FEATS:
        z=sign(feat[name][mask])
        out["rules"][name]={"correct":int(np.sum(z==yt)),"wrong":int(np.sum(z==-yt)),"abstain":int(np.sum(z==0))}
    return out
def stats(truth,feat,mask):
    return {"all":diagnostic(truth,feat,mask&(abs(truth)>EPS)),
            "appreciable":diagnostic(truth,feat,mask&(abs(truth)>.01))}
def add(a,z):
    for kind in ("all","appreciable"):
        a[kind]["eligible"]+=z[kind]["eligible"]
        for k in FEATS:
            for key in ("correct","wrong","abstain"):a[kind]["rules"][k][key]+=z[kind]["rules"][k][key]
def empty():return {k:{"eligible":0,"rules":{n:{q:0 for q in ("correct","wrong","abstain")} for n in FEATS}} for k in ("all","appreciable")}
def reference_checks():
    ref=json.loads((b.ROOT/"research/molecular_conservation/ECH02D_EXECUTED_MATING_FEEDBACK_20261202.json").read_text())
    lookup={(x["c"],x["d"],x["rho"]):x for x in ref["grid_t1_t20_aggregate"]}
    count=0
    for c,d,rho in itertools.product(CS,DS,RHOS):
        T,*_=kernel(c,d,rho,np.full((4,4),.25),PROFILES["homogeneous"])
        V=values(T,c)
        for x,label in ((b.A,"spread20"),(b.B,"clustered20")):
            for k,old in lookup[c,d,rho][label].items():
                assert abs(V[20][k][IX[x]]-old)<EPS
                count+=1
        if (c,d,rho) in ((.5,.25,0.),(1.,.75,.5)):
            old=b.kernel(c,d,rho)
            # All ordered source rows aggregate to the original sorted chain.
            for i in range(N):
                z=np.bincount(b.MAP,weights=T[i],minlength=b.NSTATE)
                assert np.allclose(z,old[b.MAP[i]],atol=1e-12,rtol=0)
    assert count==168
    return count
def run():
    b.verify_local();repro=reference_checks()
    A,B,don,rec=edges();K=TOTAL[A]
    i0={(k,r):init(k,r) for k,r in itertools.product(BUDGETS,b.RHOS)}
    sum_edges=empty();sum_carry=empty();by_family={};by_budget={str(k):{"edges":empty(),"carry":empty()} for k in BUDGETS}
    cert_counts=Counter();checks=0;worst=0.;edge_bad=0;carry_bad=0;bad_cert=Counter()
    max_wrong_edge=None;max_wrong_carry=None;cells=[]
    for hn,pn,c,d,rho in itertools.product(GRAPHS,PROFILES,CS,DS,RHOS):
        p=PROFILES[pn]
        T,W,f,lam,q,mean=kernel(c,d,rho,GRAPHS[hn],p)
        V=values(T,c)
        feats={"next_adults":mean,"next_nonextinct":V[1]["prob_nonextinct"],"total_f":f.sum(1),
            "local_pairs":(X*(X-1)//2).sum(1),"occupied":(X>0).sum(1),
            "homogeneous_p_next_adults":b.C*.65*q.sum(1)}
        truth=V[20]["prob_nonextinct"][B]-V[20]["prob_nonextinct"][A]
        ef={k:v[B]-v[A] for k,v in feats.items()}
        L=f[A,don]-b.supply(X[A,don]-1,c)
        G=b.supply(X[A,rec]+1,c)-f[A,rec]
        delta=b.R*(G[:,None]*W[:,rec].T-L[:,None]*W[:,don].T)
        assert np.max(abs(delta-(lam[B]-lam[A])))<EPS
        equal=np.max(abs(delta),axis=1)<=EPS
        up=(np.min(delta,axis=1)>=-EPS)&~equal
        down=(np.max(delta,axis=1)<=EPS)&~equal
        undec=~(equal|up|down)
        cert=np.full(len(A),"undecided",dtype="<U16");cert[up]="nondecrease";cert[down]="nonincrease";cert[equal]="equal"
        for name,n in Counter(cert.tolist()).items():cert_counts[name]+=n
        for t in (1,5,20):
            for endpoint in ENDPOINTS:
                h=V[t][endpoint][B]-V[t][endpoint][A]
                err=max(float(np.max(abs(h[equal]),initial=0)),float(np.max(-h[up],initial=0)),float(np.max(h[down],initial=0)))
                worst=max(worst,err);assert err<EPS
                checks+=int(np.sum(~undec))
        allmask=np.ones(len(A),bool)
        es=stats(truth,ef,allmask);add(sum_edges,es)
        fam=hn+"/"+pn
        if fam not in by_family:by_family[fam]={"edges":empty(),"carry":empty()}
        add(by_family[fam]["edges"],es)
        for k in BUDGETS:add(by_budget[str(k)]["edges"],stats(truth,ef,K==k))
        wrong=(sign(truth)*sign(ef["next_adults"])==-1)
        appwrong=wrong&(abs(truth)>.01)
        edge_bad+=int(appwrong.sum())
        for name,n in Counter(cert[appwrong].tolist()).items():bad_cert[name]+=n
        if wrong.any():
            ix=int(np.argmax(np.where(wrong,abs(truth),-1)))
            z={"graph":hn,"quality":pn,"c":c,"d":d,"rho":rho,"K":int(K[ix]),"from":X[A[ix]].tolist(),"to":X[B[ix]].tolist(),
                "donor":int(don[ix]),"recipient":int(rec[ix]),"certificate":str(cert[ix]),"delta_P20":float(truth[ix]),
                "P20_before":float(V[20]["prob_nonextinct"][A[ix]]),"P20_after":float(V[20]["prob_nonextinct"][B[ix]]),
                "features":{k:float(v[ix]) for k,v in ef.items()},
                "expected_N1_before":float(mean[A[ix]]),"expected_N1_after":float(mean[B[ix]]),
                "delta_pressure":delta[ix].tolist()}
            if max_wrong_edge is None or abs(z["delta_P20"])>abs(max_wrong_edge["delta_P20"]):max_wrong_edge=z
        cr=[];cf={k:[] for k in FEATS};ck=[]
        for k,ri in itertools.product(BUDGETS,b.RHOS[1:]):
            dv=i0[k,ri]-i0[k,0.]
            y=float(dv@V[20]["prob_nonextinct"])
            cr.append(y);ck.append(k)
            for name,v in feats.items():cf[name].append(float(dv@v))
            if sign(y)*sign(cf["next_adults"][-1])==-1:
                carry_bad+=int(abs(y)>.01)
                z={"graph":hn,"quality":pn,"c":c,"d":d,"rho":rho,"K":k,"rho_initial":ri,"delta_P20":y,
                   "features":{name:v[-1] for name,v in cf.items()},
                   "P20_before":float(i0[k,0.]@V[20]["prob_nonextinct"]),
                   "P20_after":float(i0[k,ri]@V[20]["prob_nonextinct"])}
                if max_wrong_carry is None or abs(y)>abs(max_wrong_carry["delta_P20"]):max_wrong_carry=z
        cr=np.asarray(cr);ck=np.asarray(ck);cf={k:np.asarray(v) for k,v in cf.items()}
        cs=stats(cr,cf,np.ones(len(cr),bool));add(sum_carry,cs);add(by_family[fam]["carry"],cs)
        for k in BUDGETS:add(by_budget[str(k)]["carry"],stats(cr,cf,ck==k))
        cells.append({"graph":hn,"quality":pn,"c":c,"d":d,"rho":rho,"edges":es,"carry":cs,
                      "certificate_counts":dict(Counter(cert.tolist()))})
    assert len(cells)==72 and sum(cert_counts.values())==79488
    assert checks==9*(79488-cert_counts["undecided"])
    assert edge_bad==sum_edges["appreciable"]["rules"]["next_adults"]["wrong"]
    assert carry_bad==sum_carry["appreciable"]["rules"]["next_adults"]["wrong"]
    return {"protocol":LOCK,"status":"ECH02G_ORDERED_LANDSCAPE_TRANSFER_COMPLETE","ordered_states":N,
      "hypothetical_not_fitted":True,"persistent_fixed_patch_quality":True,"temporal_random_shock_correlation_tested":False,
      "molecular_validation":False,"benchmark_D_values_reproduced":repro,"new_kernels":len(cells),
      "edge_comparisons":79488,"carryover_comparisons":288,"certificate_counts":dict(cert_counts),
      "certificate_endpoint_checks":checks,"largest_certificate_violation":worst,
      "edge_diagnostics":sum_edges,"carryover_diagnostics":sum_carry,"by_family":by_family,"by_budget":by_budget,
      "appreciable_wrong_next_adults_by_certificate":dict(bad_cert),
      "largest_next_adults_sign_failure_edge":max_wrong_edge,"largest_next_adults_sign_failure_carryover":max_wrong_carry,
      "per_kernel":cells}
def main():
    subprocess.run(["git","merge-base","--is-ancestor",LOCK,"HEAD"],cwd=b.ROOT,check=True)
    d=run();p=b.ROOT/"source_receipt/ech02g.json";p.parent.mkdir(exist_ok=True)
    p.write_text(json.dumps(d,indent=2)+"\n")
    print(json.dumps({k:v for k,v in d.items() if k!="per_kernel"},indent=2))
if __name__=="__main__":main()
