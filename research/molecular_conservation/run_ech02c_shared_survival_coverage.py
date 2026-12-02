#!/usr/bin/env python3
"""ECH02C exact coverage distributions; no individual or location identifiers."""
import json,math,subprocess,itertools
from collections import defaultdict
import numpy as np
import run_ech02a_stage_transfer as base

LOCK="367eda11ac8728d1b6b7c511c4de9f8c4d703cd2"
GRID=(0.,.05,.10,.20,.40,.60)
def logchoose(n,k):
    return math.lgamma(n+1)-math.lgamma(k+1)-math.lgamma(n-k+1)
def logbeta(a,b):
    return math.lgamma(a)+math.lgamma(b)-math.lgamma(a+b)
def logweight(n,k,p,rho):
    if not 0<p<1:raise ValueError("nondegenerate p required")
    if rho==0:
        return logchoose(n,k)+k*math.log(p)+(n-k)*math.log1p(-p)
    a=p*(1/rho-1);b=(1-p)*(1/rho-1)
    return logchoose(n,k)+logbeta(a+k,b+n-k)-logbeta(a,b)
def conditional(n,K,rho):
    n=[int(v) for v in n if v>0]; N=sum(n)
    if K<0 or K>N:raise ValueError("invalid fixed total")
    if K==0:return np.array([1.]),0.
    if K==N:
        a=np.zeros(len(n)+1);a[-1]=1.
        return a,float(sum(v*(v-1)//2 for v in n))
    p=K/N; U=min(K,len(n))
    # Joint distribution of total survivors and positive circles, and
    # first moment of pair count for each total. Truncation at K is exact.
    a=np.zeros((K+1,U+1));a[0,0]=1.
    pair=np.zeros(K+1)
    for v in n:
        logs=np.array([logweight(v,k,p,rho) for k in range(min(v,K)+1)])
        w=np.exp(logs-logs.max())
        na=np.zeros_like(a);npair=np.zeros_like(pair)
        mass=a.sum(axis=1)
        for k,wk in enumerate(w):
            stop=K+1-k
            if k:
                na[k:,1:]+=wk*a[:stop,:-1]
            else:
                na+=wk*a
            npair[k:]+=wk*(pair[:stop]+mass[:stop]*(k*(k-1)/2))
        total=na.sum()
        if not total>0:raise ValueError("zero recursion mass")
        a=na/total;pair=npair/total
    z=float(a[K].sum())
    if not z>0:raise ValueError("zero conditioning mass")
    u=a[K]/z
    if abs(u.sum()-1)>1e-12 or np.any(u<0):raise ValueError("invalid conditional distribution")
    return u,float(pair[K]/z)
def discrete_quantile(p,q):
    return min(len(p)-1,int(np.searchsorted(np.cumsum(p),q,side="left")))
def distribution_summary(p,observed):
    support=np.flatnonzero(p>0)
    return {"expected_positive_circles":float(np.arange(len(p))@p),
            "positive_circles_q025_median_q975":[discrete_quantile(p,q) for q in (.025,.5,.975)],
            "prob_positive_circles_le_observed":float(p[:observed+1].sum()),
            "positive_circle_support":[int(support[0]),int(support[-1])],
            "probability_mass_sum":float(p.sum())}
def unconditional_example(rho):
    n=10;m=10;p=98/914
    q=1-math.exp(logweight(n,0,p,rho))
    tail=sum(math.comb(m,k)*q**k*(1-q)**(m-k) for k in range(7,m+1))
    return {"rho_scenario":rho,"expected_total_survivors":m*n*p,
            "expected_occupied_units":m*q,"prob_at_least_seven_occupied":tail,
            "variance_total_survivors":m*n*p*(1-p)*(1+(n-1)*rho)}
def exact_source(records):
    strata=defaultdict(list)
    for r in records:strata[(r[0],r[1])].append((r[5],r[6]))
    groups=[strata[k] for k in sorted(strata)]
    observed=sum(r[6]>0 for r in records)
    pairs=sum(r[6]*(r[6]-1)//2 for r in records)
    N=sum(r[5] for r in records);K=sum(r[6] for r in records)
    if (len(records),len(groups),N,K,observed,pairs,sum(r[5]>0 for r in records))!=(1278,91,914,98,56,81,306):
        raise ValueError("prior ECH02A/B denominators changed")
    out=[]
    for rho in GRID:
        u=np.array([1.]);epair=0.
        for g in groups:
            n=[x[0] for x in g];s=sum(x[1] for x in g)
            ps,e=conditional(n,s,rho)
            u=np.convolve(u,ps);epair+=e
            if rho==0:
                t=sum(n)
                exact=(s*(s-1)*sum(v*(v-1) for v in n)/(2*t*(t-1))) if t>1 else 0.
                if abs(exact-e)>1e-10:raise ValueError("hypergeometric pair expectation mismatch")
        if abs(u.sum()-1)>1e-10:raise ValueError("global mass mismatch")
        v=distribution_summary(u,observed)
        v.update(rho_scenario=rho,expected_within_circle_survivor_pairs=epair,
                 total_survivors_conditioned=K)
        out.append(v)
    return {"circle_count":len(records),"positive_initial_circles":sum(r[5]>0 for r in records),
            "site_year_strata":len(groups),"initial_seedlings":N,"total_age8_survivors":K,
            "observed_positive_circles":observed,"observed_within_circle_pairs":pairs,
            "observed_inverse_simpson_effective_circles":K*K/(K+2*pairs),
            "conditional_scenarios":out}
def selftest():
    # Exact enumeration of small unequal-size circles, for every fixed scenario.
    n=[1,2,3];K=3;p=K/sum(n)
    for rho in GRID:
        pp=np.zeros(4);ep=0.;z=0.
        for k in itertools.product(*(range(v+1) for v in n)):
            if sum(k)!=K:continue
            w=math.exp(sum(logweight(v,j,p,rho) for v,j in zip(n,k)))
            pp[sum(j>0 for j in k)]+=w
            ep+=w*sum(j*(j-1)//2 for j in k);z+=w
        a,b=conditional(n,K,rho)
        assert np.allclose(a,pp/z,atol=1e-12) and abs(b-ep/z)<1e-12
        # Deterministic strata and Jensen bound.
        a,b=conditional([0,2,3],0,rho);assert a.tolist()==[1.] and b==0.
        a,b=conditional([0,2,3],5,rho);assert a.tolist()==[0.,0.,1.] and b==4.
        a,b=conditional([0,0],0,rho);assert a.tolist()==[1.] and b==0.
        e=unconditional_example(rho)
        ref=unconditional_example(0.)
        assert e["expected_total_survivors"]==ref["expected_total_survivors"]
        assert e["expected_occupied_units"]<=ref["expected_occupied_units"]+1e-12
        if rho>0:assert e["prob_at_least_seven_occupied"]<ref["prob_at_least_seven_occupied"]
    # Independent stratum convolution vs enumeration of two simple strata.
    a,b=conditional([1,2],2,0.);c,d=conditional([2,2],2,0.)
    u=np.convolve(a,c)
    assert abs(u.sum()-1)<1e-12 and abs(np.arange(len(u))@u-(np.arange(len(a))@a+np.arange(len(c))@c))<1e-12
    assert abs(b-1/3)<1e-12 and abs(d-1/3)<1e-12
def run():
    out={"protocol":LOCK,"status":"PENDING","posthoc_scenario":True,"raw_records_exported":False,
         "causal_effect_identified":False,"molecular_validation":False,"rho_estimated":False,
         "prior_ech02a_conditional_support_stop_preserved":True}
    try:
        subprocess.run(["git","merge-base","--is-ancestor",LOCK,"HEAD"],cwd=base.ROOT,check=True)
        selftest()
        f=base.official_drum(base.HANDLES["ECH02"])
        raw={k:base.pinned(f,k,v) for k,v in base.HASHES.items()}
        info={};rs,years=base.prepare(base.rows(raw["mating_potential.csv"]),base.rows(raw["seedling_demography.csv"]),
            raw["aster_analysis.R"].decode("utf-8-sig"),raw["readme.txt"].decode("utf-8-sig"),info)
        out.update(exact_source(rs))
        out["unconditional_hypothetical"]= [unconditional_example(rho) for rho in GRID]
        out["source_sha256"]=base.HASHES
        out["status"]="ECH02C_EXACT_SCENARIOS_COMPLETE"
    except Exception as e:
        out.update(status="ECH02C_STOP",reason=str(e)[:160] if isinstance(e,(base.Stop,ValueError)) else type(e).__name__)
    return out
if __name__=="__main__":print(json.dumps(run(),indent=2))
