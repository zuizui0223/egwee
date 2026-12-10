#!/usr/bin/env python3
"""PC03 — original-source germinable-seed weighted parental contribution.

One experimental generation, estimated output; not empirical temporal Ne.
Protocol and source-only amendment frozen before new results.
"""
from collections import Counter, defaultdict
from pathlib import Path
from unittest.mock import patch
import argparse, json, math, random, statistics
from audit_qpf007_partner_parentage_ids import author_bytes,tabular,FILE_MAIN,FILE_PATERNITY
from audit_qpf007_published_author_code_roles import code_source
import test_qpf007_contact_parentage_conditional_null as prior

MISSING={"","NA","NaN","nan","NULL","None"}
TREAT={"1":"low","2":"medium","4":"high"}
EXPECTED={"low":6,"medium":6,"high":4}

def number(x):
    if x.strip() in MISSING:return None
    a=float(x)
    if not math.isfinite(a):raise ValueError("nonfinite numeric source field")
    return a

def summarize(x):
    return {"mean":statistics.mean(x),"median":statistics.median(x),"range":[min(x),max(x)]}

def percentile(x,p):
    y=sorted(x); z=(len(y)-1)*p; lo=int(z); hi=min(lo+1,len(y)-1)
    return y[lo]+(z-lo)*(y[hi]-y[lo])

def metrics(roster,weights,counts,uniform_other=False):
    total=sum(weights.values())
    if total<=0:raise ValueError("empty weight denominator")
    u={i:weights[i]/total for i in roster}
    v={i:0.0 for i in roster}
    s=0.
    for m in roster:
        if u[m]==0:continue
        p=counts[m]; n=sum(p.values())
        if n<=0:raise ValueError("positive mother without paternity")
        fs=p.get(m,0)/n
        s+=u[m]*fs
        if uniform_other:
            v[m]+=u[m]*fs
            for f in roster:
                if f!=m:v[f]+=u[m]*(1-fs)/(len(roster)-1)
        else:
            for f,k in p.items():v[f]+=u[m]*k/n
    assert abs(sum(u.values())-1)<1e-10 and abs(sum(v.values())-1)<1e-10
    uu=sum(x*x for x in u.values()); vv=sum(x*x for x in v.values())
    uv=sum(u[i]*v[i] for i in roster)
    S=sum(((u[i]+v[i])/2)**2 for i in roster)
    assert abs(S-(uu+vv+2*uv)/4)<1e-12
    a=1-S; d=s/2; b=S; c=(1-s)/2
    l=(a+d+math.sqrt((a-d)**2+4*b*c))/2
    assert 0<=l<1 and 0<=s<=1+1e-10
    return {"maternal_D":1/uu,"paternal_D":1/vv,"combined_D":1/S,
            "selfing":s,"founder_sharing_independent_draws":S/2,
            "maternal_component_S":uu/4,"paternal_component_S":vv/4,
            "cross_role_component_S":uv/2,"hypothetical_repeated_law_Ne":1/(2*(1-l)),
            "first_generation_F_unrelated_founders":s/2}

def synthetic():
    r=["a","b"]
    w={"a":1.,"b":1.}; c={"a":Counter(b=1),"b":Counter(a=1)}
    a=metrics(r,w,c);b=metrics(r,w,c,True)
    assert a==b and abs(a["combined_D"]-2)<1e-12 and a["selfing"]==0
    w={"a":3.,"b":1.}; c={"a":Counter(a=2),"b":Counter(a=1)}
    a=metrics(r,w,c); assert abs(a["selfing"]-.75)<1e-12
    assert abs(a["combined_D"]-1/(.875**2+.125**2))<1e-12
    b=metrics(r,w,c,True);assert a==b
    print("PC03_SYNTHETIC_PASS",flush=True)

def analysis():
    raw=author_bytes()
    src,sha,size=code_source()
    assert sha=="a8e47abb7b2b4e7d6f85574fa6444eddd35a2bf0537592eccb4354fabb2402e9"
    assert "SR_all_fem=nbGr_viab_sum" in src and "SR_all_fem=nbGr_SR_sum" in src
    with patch.object(prior,"author_bytes",return_value=raw):
        kids,selfs,contacts,source=prior.load_source()
    _,main=tabular(raw[FILE_MAIN],("session","ID_full","poll_treat","nbGr_SR_sum","nbGr_viab_sum"))
    _,pat=tabular(raw[FILE_PATERNITY],("offspring_id","known_id","candidate_id"))
    assert len(main)==160 and len(pat)==1099 and len({r[0] for r in pat})==1099
    roster=defaultdict(list); t_by=defaultdict(set); weights=defaultdict(dict)
    diagnostics=Counter(); mother_map={}
    for session,i,t,rawseed,viable in main:
        assert i not in mother_map
        mother_map[i]=session;roster[session].append(i);t_by[session].add(t)
        a,b=number(rawseed),number(viable)
        if a is None:diagnostics["missing_raw_seed"]+=1
        if b is None and a==0:
            b=0.;diagnostics["structural_zero_viable_weight"]+=1
        if b is None:diagnostics["missing_viable_weight"]+=1
        if a is not None and b is not None and (a<0 or b<0 or b>a+1e-6):
            diagnostics["invalid_viable_or_seed_weight"]+=1
        weights[session][i]=b
    assert len(roster)==16 and all(len(x)==10 for x in roster.values())
    assert all(len(x)==1 for x in t_by.values())
    group={s:TREAT[next(iter(v))] for s,v in t_by.items()}
    assert Counter(group.values())==EXPECTED
    counts=defaultdict(Counter); pairs=defaultdict(list)
    for _,m,f in pat:
        assert mother_map[m]==mother_map[f]
        counts[m][f]+=1;pairs[mother_map[m]].append((m,f))
    assert sum(map(len,kids.values()))==741 and sum(selfs.values())==358
    for s in roster:
        assert Counter(x for x in pairs[s] if x[0]!=x[1])==Counter(kids[s])
        assert sum(m==f for m,f in pairs[s])==selfs[s]
    group_cov={}
    for g in EXPECTED:
        ss=[s for s in roster if group[s]==g]
        ids=[(s,i) for s in ss for i in roster[s]]
        npos=sum(weights[s][i] is not None and weights[s][i]>0 for s,i in ids)
        miss=sum(weights[s][i] is not None and weights[s][i]>0 and not counts[i] for s,i in ids)
        zeroassigned=sum(weights[s][i]==0 and bool(counts[i]) for s,i in ids)
        unkn=sum(weights[s][i] is None for s,i in ids)
        empty=sum(not any(weights[s][i] is not None and weights[s][i]>0 for i in roster[s]) for s in ss)
        diagnostics["positive_weight_no_assignment"]+=miss
        diagnostics["zero_weight_with_assignment"]+=zeroassigned
        diagnostics["sessions_without_positive_weight"]+=empty
        group_cov[g]={"sessions":len(ss),"adults":len(ids),"positive_weight_mothers":npos,"positive_weight_no_assignment":miss,
                      "zero_weight_with_assignment":zeroassigned,"missing_weights":unkn,
                      "assigned_offspring":sum(len(pairs[s]) for s in ss)}
    base={"schema_source":source,"group_coverage":group_cov,"diagnostics":dict(diagnostics),
          "original_programmes":1,"sessions":16,"adults":160,"assigned_offspring":1099,
          "outcross":741,"self":358,"source_rows_or_ids_exported":False,
          "actual_Ne_or_recruited_cohort_measured":False}
    stops=["missing_raw_seed","missing_viable_weight","invalid_viable_or_seed_weight","positive_weight_no_assignment",
           "zero_weight_with_assignment","sessions_without_positive_weight"]
    if any(diagnostics[k] for k in stops):
        return {**base,"status":"PC03_COVERAGE_STOP","treatment_contrast_computed":False}
    rows=defaultdict(list)
    for s in sorted(roster):
        rr=roster[s]; w=weights[s]; sample={i:sum(counts[i].values()) for i in rr}
        a=metrics(rr,w,counts); b=metrics(rr,w,counts,True); c=metrics(rr,sample,counts)
        assert abs(a["selfing"]-b["selfing"])<1e-12
        row={**a,"total_germinable_seed_estimate":sum(w.values()),
             "positive_mothers":sum(x>0 for x in w.values()),
             "uniform_other_combined_D":b["combined_D"],
             "uniform_other_founder_sharing":b["founder_sharing_independent_draws"],
             "observed_minus_uniform_sharing":a["founder_sharing_independent_draws"]-b["founder_sharing_independent_draws"],
             "sample_weight_combined_D":c["combined_D"],"sample_weight_selfing":c["selfing"],
             "weighted_minus_sample_D":a["combined_D"]-c["combined_D"],
             "weighted_minus_sample_selfing":a["selfing"]-c["selfing"]}
        rows[group[s]].append(row)
    keys=list(rows["low"][0])
    stats={g:{k:summarize([x[k] for x in rr]) for k in keys} for g,rr in rows.items()}
    rng=random.Random(20261210); low=rows["low"];high=rows["high"]
    boots={k:[] for k in keys}
    for _ in range(4000):
        l=[rng.choice(low) for _ in low];h=[rng.choice(high) for _ in high]
        for k in keys:boots[k].append(statistics.mean(r[k] for r in l)-statistics.mean(r[k] for r in h))
    diffs={k:{"low_minus_high":stats["low"][k]["mean"]-stats["high"][k]["mean"],
              "whole_session_percentile_interval":[percentile(boots[k],.025),percentile(boots[k],.975)]} for k in keys}
    return {**base,"status":"PC03_WEIGHTED_SOURCE_COMPLETE","treatment_contrast_computed":True,
            "group_stats":stats,"descriptive_low_minus_high":diffs,"bootstraps":4000,
            "not_independent_of_PC01_PC02":True,"within_mother_paternity_sampling_uncertainty_included":False}

def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true");p.add_argument("--output",type=Path)
    a=p.parse_args()
    if a.self_test:synthetic();return 0
    if not a.output:p.error("--output required")
    try:r=analysis()
    except Exception as e:r={"status":"PC03_SOURCE_OR_SCHEMA_STOP","error_type":type(e).__name__,"reason":str(e)[:200]}
    a.output.write_text(json.dumps(r,indent=2,sort_keys=True)+"\n")
    print(json.dumps(r,sort_keys=True),flush=True)
    return 0 if r["status"] in ("PC03_WEIGHTED_SOURCE_COMPLETE","PC03_COVERAGE_STOP") else 1
if __name__=="__main__":raise SystemExit(main())
