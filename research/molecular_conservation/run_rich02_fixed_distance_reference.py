#!/usr/bin/env python3
"""RICH02 frozen distance-odds sensitivity, 2026-12-06.

After source-only RICH01/A, but before calculating matched-subset concentration:
use all 883 exactly shared slingCd records, same cohort, 294 legacy circles,
66 canonical site-year strata. Preserve BOTH age-eight source definitions;
97 legacy and 98 Richardson survivors, one discordant status. Do not select
one definition by results, remove that individual, or fit a distance effect.

Source-stored distMat1 is the distance candidate (positive, constant within
ID; publication models maternal distance on log scale, and deposited code
contains log(distMat1), but direct field glossary is unavailable).
Scenario 0: uniform allocation conditional on each endpoint's site-year K.
Scenario 1: individual odds proportional to distMat1**b, with fixed
b=log(2.1)/log(2), motivated by the published age-eight odds ratio 2.1 per
distance doubling (Richardson et al. 2024 DOI 10.1002/ecy.4331).
This is a sensitivity reference, NOT a refit or reproduction of their aster
model, nor independent evidence because cohorts overlap. Common scaling of
distances within a stratum cancels under conditioning. No other slopes,
thresholds, covariates, endpoint variants, or post-result selection.

Compute exact distribution of occupied circle-years U by polynomial recursion
and expected within-circle survivor pairs A. Tail Pr(U<=observed) is posthoc
descriptive, not an independent confirmatory p-value. Compare both models on
the same matched population. If observed U remains below the weighted central
95% range, this specified individual-odds heterogeneity does not account for
the observed concentration; no causal claim about maternal distance or
shared survival. If within range, report attenuation and do not optimize.
No raw IDs, coordinates, original rows, or fitted models exported.
"""
import itertools,json,math
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
import audit_richardson_matched_cohort as a
import run_ech02c_shared_survival_coverage as prev

ROOT=Path(__file__).resolve().parents[2]
BETA=math.log(2.1)/math.log(2.0)
def weighted(groups,K,beta):
    # A stratum's group lists are positive raw distance candidates.
    N=sum(len(g) for g in groups)
    if not 0<=K<=N:raise ValueError("invalid survivor budget")
    if K==0:return np.array([1.]),0.
    if K==N:
        u=np.zeros(len(groups)+1);u[-1]=1.
        return u,float(sum(len(g)*(len(g)-1)//2 for g in groups))
    U=min(K,len(groups))
    # Common scaling of odds cancels when conditioning on sum S_i=K.
    logw=[beta*math.log(v) for g in groups for v in g]
    center=sum(logw)/N
    mass=np.zeros((K+1,U+1));mass[0,0]=1.
    pair=np.zeros(K+1)
    for g in groups:
        # Coefficient of z^k = sum of products of individual odds
        # over subsets of size k in this circle.
        coeff=np.array([1.])
        for d in g:
            coeff=np.convolve(coeff,[1.,math.exp(beta*math.log(d)-center)])[:K+1]
        coeff/=coeff.max()
        nxt=np.zeros_like(mass);npair=np.zeros_like(pair)
        sums=mass.sum(axis=1)
        for k,w in enumerate(coeff):
            stop=K+1-k
            if k==0:nxt+=w*mass
            else:nxt[k:,1:]+=w*mass[:stop,:-1]
            npair[k:]+=w*(pair[:stop]+sums[:stop]*(k*(k-1)/2))
        norm=nxt.sum()
        if not norm>0:raise ValueError("zero recursion mass")
        mass=nxt/norm;pair=npair/norm
    z=mass[K].sum()
    if not z>0:raise ValueError("zero conditioned mass")
    p=mass[K]/z
    assert abs(p.sum()-1)<1e-10 and np.all(p>=0)
    return p,float(pair[K]/z)
def selftest():
    groups=[[2.,4.],[6.],[10.,18.,23.]]
    ids=[(i,d) for i,g in enumerate(groups) for d in g]
    for K in range(len(ids)+1):
        for beta in (0.,BETA):
            u,e=weighted(groups,K,beta)
            brute=np.zeros(len(groups)+1);p=0.;z=0.
            for sel in itertools.combinations(ids,K):
                counts=Counter(i for i,d in sel)
                w=math.prod(d**beta for i,d in sel)
                brute[len(counts)]+=w;z+=w
                p+=w*sum(n*(n-1)//2 for n in counts.values())
            assert np.max(abs(np.pad(u,(0,len(brute)-len(u)))-brute/z))<1e-12
            assert abs(e-p/z)<1e-12
            if beta==0:
                q,f=prev.conditional([len(g) for g in groups],K,0.)
                assert np.max(abs(u-q))<1e-12 and abs(e-f)<1e-12
    u,e=weighted(groups,3,BETA);v,f=weighted([[7*d for d in g] for g in groups],3,BETA)
    assert np.max(abs(u-v))<1e-12 and abs(e-f)<1e-12
def get_matched():
    m=a.js(a.FIG)
    assert m["id"]==23808870 and m["doi"]=="10.6084/m9.figshare.23808870.v1"
    new=a.grouped(a.rows(a.source(m,"data.csv",a.NEW_HASH)))
    f=a.official_drum("11299/227155")
    mating=a.rows(a.pinned(f,"mating_potential.csv",a.HASHES["mating_potential.csv"]))
    seed=a.rows(a.pinned(f,"seedling_demography.csv",a.HASHES["seedling_demography.csv"]))
    rcode=a.pinned(f,"aster_analysis.R",a.HASHES["aster_analysis.R"]).decode("utf-8-sig")
    rec={};sites=a.canonical_sites(mating,rcode,rec)
    circles={a.c(r["focalCd"]) for r in mating}
    assert len(circles)==1278
    old=a.grouped([r for r in seed if a.c(r["focalCd"]) in circles])
    common=sorted(set(old)&set(new))
    assert (len(old),len(new),len(common))==(914,886,883)
    strata=defaultdict(lambda:defaultdict(list))
    obs=Counter();seen_circles=set();discord=0
    for sid in common:
        oc,oy=a.person(old[sid]);nc,ny=a.person(new[sid])
        assert oc==nc
        circ={a.c(r["focalCd"]) for r in old[sid]}
        assert len(circ)==1
        circ=next(iter(circ));site=sites[circ.split("-")[0]]
        ds={float(a.c(r["distMat1"])) for r in new[sid]}
        assert len(ds)==1
        dist=next(iter(ds));assert math.isfinite(dist) and 0<dist
        y0=oy[oc+8];y1=ny[nc+8]
        assert y0 in (0,1) and y1 in (0,1)
        obs["legacy"]+=y0;obs["richardson"]+=y1;discord+=y0!=y1
        strata[(site,oc-1)][circ].append((dist,y0,y1))
        seen_circles.add(circ)
    assert (len(strata),len(seen_circles),obs["legacy"],obs["richardson"],discord)==(66,294,97,98,1)
    return [[strata[k][c] for c in sorted(strata[k])] for k in sorted(strata)]
def exact(groups,idx):
    all_counts=[sum(r[idx] for r in g) for s in groups for g in s]
    observed=sum(v>0 for v in all_counts);pair=sum(v*(v-1)//2 for v in all_counts)
    results={}
    for label,beta in (("uniform",0.),("fixed_distance_odds",BETA)):
        p=np.array([1.]);e=0.
        for s in groups:
            K=sum(r[idx] for g in s for r in g)
            ds=[[r[0] for r in g] for g in s]
            u,f=weighted(ds,K,beta)
            if beta==0.:
                v,ff=prev.conditional([len(g) for g in ds],K,0.)
                assert np.max(abs(u-v))<1e-10 and abs(f-ff)<1e-10
            p=np.convolve(p,u);e+=f
        assert abs(p.sum()-1)<1e-10
        summary=prev.distribution_summary(p,observed)
        summary.update(beta=beta,odds_ratio_per_doubling=2**beta,expected_pairs=e,
                       observed_minus_expected_U=observed-summary["expected_positive_circles"],
                       observed_below_central95=observed<summary["positive_circles_q025_median_q975"][0])
        results[label]=summary
    return {"observed_survivors":sum(all_counts),"observed_positive_circles":observed,"observed_pairs":pair,"references":results}
def run():
    selftest()
    g=get_matched()
    result={"status":"RICH02_FIXED_DISTANCE_REFERENCE_COMPLETE","matched_seedlings":883,
            "matched_circles":294,"site_year_strata":66,"age8_source_disagreements":1,
            "no_fitted_distance_effect":True,"posthoc_sensitivity":True,
            "source_field_direct_glossary_unverified":True,"raw_records_exported":False,
            "legacy":exact(g,1),"richardson":exact(g,2)}
    return result
if __name__=="__main__":
    d=run();p=ROOT/"source_receipt/rich02.json";p.parent.mkdir(exist_ok=True)
    p.write_text(json.dumps(d,indent=2)+"\n");print(json.dumps(d,indent=2))
