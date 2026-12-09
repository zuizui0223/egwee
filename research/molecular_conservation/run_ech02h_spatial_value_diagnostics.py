#!/usr/bin/env python3
"""ECH02H: fixed five-generation local values, retrospective and new-landscape diagnostics."""
import itertools,json,math,subprocess
from collections import Counter
import numpy as np
import run_ech02g_ordered_landscape_transfer as g

b=g.b
LOCK="17038b57868ed2bb25db1880fa9fc0d2af246fdb"
EPS=1e-10
RULES=("next_adults","next_nonextinct","weighted_next_adults","local_value_union","six_generation_nonextinct")
NEW_PROFILES={"gradient":np.array([.35,.55,.75,.95]),
              "first_high":np.array([.95,.55,.55,.55]),
              "first_low":np.array([.35,.75,.75,.75])}
def new_graphs():
    a=np.zeros((4,4));h=np.zeros((4,4))
    for j in range(4):
        if j<3:a[j+1,j]=.45
        if j>0:a[j-1,j]=.05
    for j in range(1,4):h[j,0]=.15;h[0,j]=.40
    out={}
    for k,H in (("directed_chain",a),("hub",h)):
        H+=np.diag(1-H.sum(axis=0))
        assert np.all(H>=0) and np.allclose(H.sum(axis=0),1,atol=1e-14,rtol=0)
        out[k]=H
    assert all(abs(p.mean()-.65)<1e-14 for p in NEW_PROFILES.values())
    return out

def proxies(T,q,p,rho,mean,V):
    v5=V[5]["prob_nonextinct"]
    u=np.empty((4,7))
    for i,n in itertools.product(range(4),range(7)):
        s=[0]*4;s[i]=n
        u[i,n]=v5[g.IX[tuple(s)]]
    assert np.max(abs(u[:,:2]))<EPS
    assert np.min(np.diff(u,axis=1))>=-EPS
    assert np.all(u>=-EPS) and np.all(u<=1+EPS)
    w=u[:,2]/u[:,2].mean()
    assert np.all(w>=0) and abs(w.mean()-1)<EPS
    n1=b.C*q*p[None,:]
    weighted=n1@w
    assert np.allclose(weighted,T@(g.X@w),atol=EPS,rtol=0)
    h=1-np.prod(1-u[np.arange(4)[None,:],g.X],axis=1)
    J=T@h
    eu=[]
    for i in range(4):
        z=q[:,i,None]
        s=np.asarray([math.comb(b.C,k) for k in g.J])*z**g.J*(1-z)**(b.C-g.J)
        ps=s@b.survival_table(float(p[i]),rho)
        eu.append(ps@u[i])
    J_check=1-np.prod(1-np.stack(eu,axis=1),axis=1)
    assert np.allclose(J,J_check,atol=EPS,rtol=0)
    return {"next_adults":mean,"next_nonextinct":V[1]["prob_nonextinct"],
            "weighted_next_adults":weighted,"local_value_union":J,
            "six_generation_nonextinct":T@v5},u,w,n1

def empty():
    return {k:{"eligible":0,"rules":{r:{"correct":0,"wrong":0,"abstain":0,
        "baseline_mistakes_corrected":0,"new_mistakes_introduced":0} for r in RULES}}
        for k in ("all","appreciable")}
def statistics(truth,ds,mask):
    out=empty()
    for kind,threshold in (("all",EPS),("appreciable",.01)):
        use=mask&(abs(truth)>threshold);y=g.sign(truth[use])
        baseline=g.sign(ds["next_adults"][use])==y
        out[kind]["eligible"]=int(use.sum())
        for name in RULES:
            z=g.sign(ds[name][use]);hit=z==y
            out[kind]["rules"][name]={"correct":int(hit.sum()),"wrong":int((z==-y).sum()),"abstain":int((z==0).sum()),
               "baseline_mistakes_corrected":int((~baseline&hit).sum()),
               "new_mistakes_introduced":int((baseline&~hit).sum())}
    return out
def add(a,z):
    for kind in ("all","appreciable"):
        a[kind]["eligible"]+=z[kind]["eligible"]
        for r in RULES:
            for k,v in z[kind]["rules"][r].items():a[kind]["rules"][r][k]+=v
def pack_score(before,after):
    return {k:{"before":float(before[k]),"after":float(after[k]),"delta":float(after[k]-before[k])} for k in RULES}
def run():
    old=json.loads((b.ROOT/"research/molecular_conservation/ECH02G_EXECUTED_ORDERED_LANDSCAPE_TRANSFER_20261205.json").read_text())
    assert old["status"]=="ECH02G_ORDERED_LANDSCAPE_TRANSFER_COMPLETE"
    A,B,don,rec=g.edges();K=g.TOTAL[A]
    inits={(k,r):g.init(k,r) for k,r in itertools.product(g.BUDGETS,b.RHOS)}
    output={};cells=[];old_failures={};total_cert_checks=0;worst=0.
    for domain,graphs,profiles in (("seen_G",g.GRAPHS,g.PROFILES),("new_directed",new_graphs(),NEW_PROFILES)):
        D={"edges":empty(),"carry":empty(),"families":{},"budgets":{str(k):{"edges":empty(),"carry":empty()} for k in g.BUDGETS},
           "largest_failures":{"edge":{},"carry":{}},"kernel_count":0,"certified_edges":0}
        for hn,pn,c,d,rho in itertools.product(graphs,profiles,g.CS,g.DS,g.RHOS):
            p=profiles[pn];T,W,f,lam,q,mean=g.kernel(c,d,rho,graphs[hn],p)
            V=g.values(T,c);truth=V[20]["prob_nonextinct"]
            F,u,w,n1=proxies(T,q,p,rho,mean,V)
            dt=truth[B]-truth[A];ds={name:v[B]-v[A] for name,v in F.items()}
            delta=lam[B]-lam[A];equal=np.max(abs(delta),axis=1)<=EPS
            up=(np.min(delta,axis=1)>=-EPS)&~equal;down=(np.max(delta,axis=1)<=EPS)&~equal
            certified=equal|up|down;ncert=int(certified.sum());D["certified_edges"]+=ncert
            for dv in list(ds.values())+[dt]:
                err=max(float(np.max(abs(dv[equal]),initial=0)),float(np.max(-dv[up],initial=0)),float(np.max(dv[down],initial=0)))
                assert err<EPS
                worst=max(worst,err);total_cert_checks+=ncert
            es=statistics(dt,ds,np.ones(len(A),bool))
            add(D["edges"],es)
            fam=hn+"/"+pn
            if fam not in D["families"]:D["families"][fam]={"edges":empty(),"carry":empty()}
            add(D["families"][fam]["edges"],es)
            for k in g.BUDGETS:add(D["budgets"][str(k)]["edges"],statistics(dt,ds,K==k))
            meta={"graph":hn,"quality":pn,"c":c,"d":d,"rho_future":rho,"survival_means":p.tolist()}
            def edge_record(ix):
                i,j=int(A[ix]),int(B[ix])
                return dict(meta,K=int(K[ix]),before=g.X[i].tolist(),after=g.X[j].tolist(),
                    P20_before=float(truth[i]),P20_after=float(truth[j]),delta_P20=float(dt[ix]),
                    proxy_scores=pack_score({k:v[i] for k,v in F.items()},{k:v[j] for k,v in F.items()}),
                    local_pair_value=u[:,2].tolist(),normalized_weights=w.tolist(),
                    expected_next_counts_before=n1[i].tolist(),expected_next_counts_after=n1[j].tolist(),
                    pressure_delta=delta[ix].tolist(),certificate="nondecrease" if up[ix] else "nonincrease" if down[ix] else "equal" if equal[ix] else "undecided")
            for r in ("weighted_next_adults","local_value_union"):
                wrong=g.sign(dt)*g.sign(ds[r])==-1
                if wrong.any():
                    ix=int(np.argmax(np.where(wrong,abs(dt),-1)))
                    z=edge_record(ix)
                    prev=D["largest_failures"]["edge"].get(r)
                    if prev is None or abs(z["delta_P20"])>abs(prev["delta_P20"]):D["largest_failures"]["edge"][r]=z
            if domain=="seen_G":
                a=old["largest_next_adults_sign_failure_edge"]
                if (hn,pn,c,d,rho)==(a["graph"],a["quality"],a["c"],a["d"],a["rho"]):
                    ix=np.flatnonzero((A==g.IX[tuple(a["from"])])&(B==g.IX[tuple(a["to"])]))
                    assert len(ix)==1
                    z=edge_record(int(ix[0]));assert abs(z["delta_P20"]-a["delta_P20"])<EPS
                    assert abs(z["proxy_scores"]["next_adults"]["delta"]-a["features"]["next_adults"])<EPS
                    old_failures["edge"]=z
            cy=[];ck=[];cf={r:[] for r in RULES}
            for k,ri in itertools.product(g.BUDGETS,b.RHOS[1:]):
                a,z=inits[k,0.],inits[k,ri];dv=z-a
                dy=float(dv@truth);cy.append(dy);ck.append(k)
                before={r:float(a@v) for r,v in F.items()};after={r:float(z@v) for r,v in F.items()}
                for r in RULES:cf[r].append(float(dv@F[r]))
                row=dict(meta,K=k,rho_initial=ri,P20_before=float(a@truth),P20_after=float(z@truth),delta_P20=dy,
                        proxy_scores=pack_score(before,after),local_pair_value=u[:,2].tolist(),normalized_weights=w.tolist(),
                        expected_next_counts_before=(a@n1).tolist(),expected_next_counts_after=(z@n1).tolist())
                for r in ("weighted_next_adults","local_value_union"):
                    if g.sign(dy)*g.sign(cf[r][-1])==-1:
                        prev=D["largest_failures"]["carry"].get(r)
                        if prev is None or abs(dy)>abs(prev["delta_P20"]):D["largest_failures"]["carry"][r]=row
                if domain=="seen_G":
                    a0=old["largest_next_adults_sign_failure_carryover"]
                    if (hn,pn,c,d,rho,k,ri)==(a0["graph"],a0["quality"],a0["c"],a0["d"],a0["rho"],a0["K"],a0["rho_initial"]):
                        assert abs(dy-a0["delta_P20"])<EPS
                        assert abs(cf["next_adults"][-1]-a0["features"]["next_adults"])<EPS
                        old_failures["carry"]=row
            cy=np.asarray(cy);ck=np.asarray(ck);cf={r:np.asarray(v) for r,v in cf.items()}
            cs=statistics(cy,cf,np.ones(len(cy),bool))
            add(D["carry"],cs);add(D["families"][fam]["carry"],cs)
            for k in g.BUDGETS:add(D["budgets"][str(k)]["carry"],statistics(cy,cf,ck==k))
            cells.append(dict(meta,domain=domain,edge_diagnostics=es,carry_diagnostics=cs,certified_edges=ncert,
                         local_value_by_n=u.tolist(),normalized_weights=w.tolist()))
            D["kernel_count"]+=1
            del T
        assert D["kernel_count"]==72
        D["edge_comparisons"]=72*len(A);D["carry_comparisons"]=72*4
        output[domain]=D
    assert set(old_failures)=={"edge","carry"}
    for k,oldk in (("edges","edge_diagnostics"),("carry","carryover_diagnostics")):
        for subset in ("all","appreciable"):
            r=output["seen_G"][k][subset];z=old[oldk][subset]
            assert r["eligible"]==z["eligible"],(k,subset,r,z)
            for f in ("next_adults","next_nonextinct"):
                assert all(r["rules"][f][a]==z["rules"][f][a] for a in ("correct","wrong","abstain")),(k,subset,f)
    criteria={}
    for k in ("edges","carry"):
        r=output["new_directed"][k]["appreciable"]["rules"]
        errors=lambda z:z["wrong"]+z["abstain"]
        criteria[k]={"baseline_errors":errors(r["next_adults"]),"primary_proxy_errors":errors(r["local_value_union"]),
                     "fewer_errors":errors(r["local_value_union"])<errors(r["next_adults"])}
    return {"protocol":LOCK,"status":"ECH02H_FIXED_SPATIAL_VALUE_COMPLETE","hypothetical_not_fitted":True,
            "independent_field_validation":False,"temporal_shock_autocorrelation_tested":False,
            "upstream_G_baselines_reproduced":True,"total_kernels":len(cells),
            "certificate_proxy_checks":total_cert_checks,"largest_certificate_violation":worst,
            "domains":output,"original_G_failure_diagnostics":old_failures,
            "primary_new_domain_criteria":criteria,"primary_gate_passed":all(x["fewer_errors"] for x in criteria.values()),
            "per_kernel":cells}

def main():
    subprocess.run(["git","merge-base","--is-ancestor",LOCK,"HEAD"],cwd=b.ROOT,check=True)
    r=run();p=b.ROOT/"source_receipt/ech02h.json";p.parent.mkdir(exist_ok=True)
    p.write_text(json.dumps(r,indent=2)+"\n")
    # Log concise aggregate; family/budget and complete kernel evidence remain in artifact.
    summary={k:v for k,v in r.items() if k not in ("per_kernel","domains")}
    summary["domains"]={k:{a:z for a,z in v.items() if a not in ("families","budgets")} for k,v in r["domains"].items()}
    print(json.dumps(summary,indent=2))
if __name__=="__main__":main()
