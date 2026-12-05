#!/usr/bin/env python3
"""ECH02F: exact local-transfer certificates and fixed sign diagnostics."""
import itertools,json,math,subprocess
from collections import Counter
import numpy as np
import run_ech02d_mating_feedback as b
import run_ech02e_matched_budget_carryover as e

LOCK="70722987696810daffb72e65353cd424389364af"
EPS=1e-10
HORIZONS=(1,5,20)
PRIMARY="prob_nonextinct"
ENDPOINTS=(PRIMARY,"expected_mating_enabled_supply","prob_three_mate_capable_patches")
FEATURES=("pairs","occupied","f","next_adults","next_nonextinct")
def sign(x):return 1 if x>EPS else -1 if x< -EPS else 0
def edges():
    found={}
    for i,x in enumerate(b.STATES):
        if sum(x) not in e.BUDGETS:continue
        for a,z in itertools.permutations(range(b.M),2):
            if not 1<=x[a]<=x[z]<b.C:continue
            y=list(x);y[a]-=1;y[z]+=1;key=(i,b.INDEX[tuple(sorted(y))])
            assert sum(y)==sum(x) and sum(v*v for v in y)>sum(v*v for v in x)
            candidate=(a,z,tuple(y))
            if key in found:
                oa,oz,_=found[key];assert (x[oa],x[oz])==(x[a],x[z])
            else:found[key]=candidate
    return [(i,j,a,z,y) for (i,j),(a,z,y) in sorted(found.items())]
def certificate(x,a,z,y,c,d):
    f=b.supply(x,c);g=b.supply(y,c)
    L=float(f[a]-g[a]);G=float(g[z]-f[z]);D=G-L
    assert L>=-EPS and G>=-EPS
    change=np.full(b.M,d*D/b.M)
    change[a]-=(1-d)*L;change[z]+=(1-d)*G
    actual=((1-d)*g+d*g.mean())-((1-d)*f+d*f.mean())
    assert np.max(np.abs(change-actual))<EPS
    threshold=None;cert="undecided"
    if abs(D)<=EPS:
        if d==1. or max(L,G)<=EPS:cert="equal"
    elif D>EPS:
        threshold=b.M*L/(b.M*L+D)
        if d>=threshold-1e-13:cert="nondecrease"
    else:
        threshold=b.M*G/(b.M*G-D)
        if d>=threshold-1e-13:cert="nonincrease"
    actual_cert=("equal" if np.max(np.abs(change))<=EPS else
                 "nondecrease" if np.min(change)>=-EPS else
                 "nonincrease" if np.max(change)<=EPS else "undecided")
    assert cert==actual_cert,(x,y,c,d,cert,actual_cert)
    return cert,threshold,D,L,G
def value_tables(T,c):
    f=b.metrics(c);mat=np.stack(list(f.values()),axis=1)
    out={}
    for t in range(1,21):
        mat=T@mat
        if t in HORIZONS:out[t]={k:mat[:,j].copy() for j,k in enumerate(f)}
    return out
def features(T,c,V):
    return {"pairs":np.sum(b.S*(b.S-1)//2,axis=1),
            "occupied":(b.S>0).sum(axis=1),
            "f":b.metrics(c)["expected_mating_enabled_supply"],
            "next_adults":V[1]["expected_adults"],
            "next_nonextinct":V[1][PRIMARY]}
def diagnostic(rows,appreciable=False):
    rr=[r for r in rows if (abs(r["truth"])>.01 if appreciable else sign(r["truth"])!=0)]
    out={}
    for name in FEATURES:
        n=Counter()
        for r in rr:
            a,z=sign(r["features"][name]),sign(r["truth"])
            n["abstain" if a==0 else "correct" if a==z else "wrong"]+=1
        out[name]={k:n[k] for k in ("correct","wrong","abstain")}
    return {"eligible":len(rr),"rules":out}
def diag_groups(rows):
    return {"all":diagnostic(rows),"appreciable":diagnostic(rows,True),
            "by_d":{str(d):diagnostic([r for r in rows if r["d"]==d]) for d in b.DS},
            "by_budget":{str(K):diagnostic([r for r in rows if r["K"]==K]) for K in e.BUDGETS}}
def counterexample(rows,k):
    z=[r for r in rows if sign(r["truth"])*sign(r["features"][k])==-1]
    return max(z,key=lambda r:abs(r["truth"])) if z else None
def run():
    b.verify_local()
    D=json.loads((b.ROOT/"research/molecular_conservation/ECH02D_EXECUTED_MATING_FEEDBACK_20261202.json").read_text())
    E=json.loads((b.ROOT/"research/molecular_conservation/ECH02E_EXECUTED_MATCHED_BUDGET_CARRYOVER_20261202.json").read_text())
    Dref={(r["c"],r["d"],r["rho"]):r for r in D["grid_t1_t20_aggregate"]}
    Eref={(r["K"],r["c"],r["d"],r["rho_i"],r["rho_f"]):r["nonextinct"] for r in E["factorial_primary_table"]}
    assert len(Dref)==36 and len(Eref)==96
    ee=edges();initials={(K,r):e.initial(K,r)[0] for K,r in itertools.product(e.BUDGETS,b.RHOS)}
    erows=[];crows=[];results={};counts=Counter();checked=0;Dchecks=0;Echecks=0;worst=0.
    for c in b.CS:
        f=b.supply(np.arange(b.C+1),c)
        assert np.all(np.diff(f)>=-EPS)
        if c<1:
            for n in range(1,b.C):
                assert abs(f[n+1]-f[n]-(1+(1-c)**(n-1)*((n+1)*c-1)))<EPS
            for n in range(1,b.C-1):
                assert abs(f[n+2]-2*f[n+1]+f[n]-c*(1-c)**(n-1)*(2-(n+2)*c))<EPS
    for c,d,rho in itertools.product(b.CS,b.DS,b.RHOS):
        T=b.kernel(c,d,rho);V=value_tables(T,c);ft=features(T,c,V)
        ref=Dref[c,d,rho]
        for x,label in ((b.A,"spread20"),(b.B,"clustered20")):
            for k,old in ref[label].items():
                assert abs(V[20][k][b.INDEX[x]]-old)<EPS;Dchecks+=1
        for i,j,a,z,y in ee:
            x=b.STATES[i];cert,thr,Df,L,G=certificate(x,a,z,y,c,d)
            counts[cert]+=1
            ds={str(t):{k:float(V[t][k][j]-V[t][k][i]) for k in ENDPOINTS} for t in HORIZONS}
            if cert!="undecided":
                for t in HORIZONS:
                    for k in ENDPOINTS:
                        v=ds[str(t)][k]
                        err=abs(v) if cert=="equal" else max(0.,-v) if cert=="nondecrease" else max(0.,v)
                        worst=max(worst,err)
                        assert err<EPS,(c,d,rho,x,y,cert,t,k,v)
                        checked+=1
            if d==1:
                assert cert!="undecided"
                if abs(Df)<=EPS:assert np.max(np.abs(T[i]-T[j]))<EPS
            erows.append(dict(K=sum(x),c=c,d=d,rho_f=rho,x=list(x),y=list(b.STATES[j]),
                donor=x[a],recipient=x[z],L=L,G=G,deltaF=Df,threshold=thr,certificate=cert,
                features={k:float(v[j]-v[i]) for k,v in ft.items()},truth=ds["20"][PRIMARY],
                endpoint_deltas=ds))
        for K,ri in itertools.product(e.BUDGETS,b.RHOS):
            v=initials[K,ri];results[K,c,d,ri,rho]=float(v@V[20][PRIMARY])
            if ri==0:continue
            dv=v-initials[K,0.]
            crows.append(dict(K=K,c=c,d=d,rho_i=ri,rho_f=rho,
                features={k:float(dv@v) for k,v in ft.items()},
                truth=float(dv@V[20][PRIMARY]),
                baseline_survival20=float(initials[K,0.]@V[20][PRIMARY]),
                exposed_survival20=float(v@V[20][PRIMARY])))
    for (K,c,d,ri,rf),r in Eref.items():
        old=results[K,c,d,0.,0.];new=results[K,c,d,ri,rf]
        assert abs(old-r["baseline"])<EPS and abs(new-old-r["total"])<EPS
        Echecks+=1
    assert Dchecks==504 and Echecks==96 and len(crows)==144 and len(erows)==len(ee)*36
    assert checked==9*sum(counts[k] for k in ("nondecrease","nonincrease","equal"))
    coverage={}
    for d in b.DS:
        rs=[r for r in erows if r["d"]==d]
        coverage[str(d)]={"n":len(rs),"certificate_counts":dict(Counter(r["certificate"] for r in rs)),
                          "nonzero_truth":sum(sign(r["truth"])!=0 for r in rs),
                          "appreciable_truth":sum(abs(r["truth"])>.01 for r in rs)}
    report={"protocol":LOCK,"status":"ECH02F_EXACT_CERTIFICATE_AUDIT_COMPLETE",
      "hypothetical_not_fitted":True,"finite_horizon_only":True,"molecular_validation":False,
      "upstream_D_values_reproduced":Dchecks,"upstream_E_factorial_rows_reproduced":Echecks,
      "unique_edges_by_K":{str(K):sum(sum(b.STATES[i])==K for i,*_ in ee) for K in e.BUDGETS},
      "edge_kernel_comparisons":len(erows),"carryover_comparisons":len(crows),
      "certificate_counts":dict(counts),"certificate_endpoint_checks":checked,
      "largest_certificate_violation":worst,"certificate_coverage_by_d":coverage,
      "edge_diagnostics":diag_groups(erows),"carryover_diagnostics":diag_groups(crows),
      "edge_counterexamples":{k:counterexample(erows,k) for k in ("f","next_adults")},
      "carryover_counterexamples":{k:counterexample(crows,k) for k in ("f","next_adults")},
      "edges":erows,"carryover":crows}
    return report
def main():
    subprocess.run(["git","merge-base","--is-ancestor",LOCK,"HEAD"],cwd=b.ROOT,check=True)
    r=run();p=b.ROOT/"source_receipt/ech02f.json";p.parent.mkdir(exist_ok=True)
    p.write_text(json.dumps(r,indent=2)+"\n")
    print(json.dumps({k:v for k,v in r.items() if k not in ("edges","carryover")},indent=2))
if __name__=="__main__":main()
