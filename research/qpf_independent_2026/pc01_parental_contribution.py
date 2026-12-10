#!/usr/bin/env python3
"""PC01 postprimary sampled paternal concentration; not Nb/Ne estimation."""
from collections import Counter, defaultdict
from pathlib import Path
from unittest.mock import patch
import argparse, json, math, random, statistics
from itertools import combinations

def observed(sires):
    n=len(sires)
    if n<2: raise ValueError("fewer than two sampled offspring")
    counts=Counter(sires)
    return sum(k*(k-1) for k in counts.values())/(n*(n-1))

def inverse_simpson(ids):
    n=len(ids)
    return n*n/sum(k*k for k in Counter(ids).values())

def expected(rows):
    n=len(rows)
    if n<2: raise ValueError("fewer than two sampled offspring")
    totals=defaultdict(float)
    diagonal=0.
    for row in rows:
        if any(p<0 or not math.isfinite(p) for p in row.values()) or not math.isclose(sum(row.values()),1,abs_tol=1e-10):
            raise ValueError("invalid null row")
        for j,p in row.items():
            totals[j]+=p
            diagonal+=p*p
    return (sum(t*t for t in totals.values())-diagonal)/(n*(n-1))

def uniform(m,roster):
    if m not in roster or len(roster)<2: raise ValueError("invalid mother/roster")
    return {j:1/(len(roster)-1) for j in roster if j!=m}

def contact_distribution(s,m,roster,contacts):
    vals={}
    for j in roster:
        if j==m:continue
        row=contacts.get((s,m,j))
        if row is None or row[10] is None:return None
        vals[j]=row[10]
    total=sum(vals.values())
    if total<=0:return None
    return {j:x/total for j,x in vals.items()}

def summary(x):
    if not x:return None
    return {"mean":statistics.mean(x),"median":statistics.median(x),"range":[min(x),max(x)]}

def quantile(x,p):
    v=sorted(x)
    i=(len(v)-1)*p
    a=int(i);b=min(a+1,len(v)-1)
    return v[a]+(i-a)*(v[b]-v[a])

def primary_summary(obs, exp):
    delta=[a-b for a,b in zip(obs,exp)]
    rng=random.Random(20261210)
    n=len(delta)
    draws=[statistics.mean(rng.choice(delta) for _ in range(n)) for _ in range(4000)]
    interval=[quantile(draws,.025),quantile(draws,.975)]
    pos=sum(d>1e-12 for d in delta)
    return {"observed":summary(obs),"uniform_expected":summary(exp),
            "delta":summary(delta),"whole_session_bootstrap_95":interval,
            "sessions_positive":pos,
            "positive_gate":interval[0]>0 and pos>=12}

def analyse():
    import test_qpf007_contact_parentage_conditional_null as prior
    from audit_qpf007_partner_parentage_ids import author_bytes,tabular,FILE_MAIN,FILE_PATERNITY
    blobs=author_bytes()
    # Reuse identical verified bytes; existing loader still checks the R code,
    # README, source row counts, session and parent-role semantics.
    with patch.object(prior,"author_bytes",return_value=blobs):
        kids,selfs,contacts,source=prior.load_source()
    _,main=tabular(blobs[FILE_MAIN],("session","ID_full"))
    _,pat=tabular(blobs[FILE_PATERNITY],("offspring_id","known_id","candidate_id"))
    roster=defaultdict(set)
    for s,i in main:roster[s].add(i)
    assert len(roster)==len(kids)==16 and set(roster)==set(kids)
    assert all(len(r)==10 for r in roster.values())
    assert sum(map(len,kids.values()))==741 and sum(selfs.values())==358
    lookup={i:s for s,ids in roster.items() for i in ids}
    allkids=defaultdict(list)
    for _,m,f in pat:
        assert lookup[m]==lookup[f]
        allkids[lookup[m]].append((m,f))
    assert sum(map(len,allkids.values()))==1099
    for s in roster:
        assert Counter((m,f) for m,f in allkids[s] if m!=f)==Counter(kids[s])
        assert sum(m==f for m,f in allkids[s])==selfs[s]
    obs=[]; exp=[]; inv=[]; allinv=[]; allpooled=[]
    co=[]; cu=[]; cc=[]; cn=0; cm=0; zeros=0; eligible_sessions=0
    coverage_mothers=0; coverage_offspring=0
    for s in sorted(roster):
        ids=sorted(roster[s])
        pairs=kids[s]
        fathers=[f for m,f in pairs]
        obs.append(observed(fathers))
        exp.append(expected([uniform(m,ids) for m,f in pairs]))
        inv.append(inverse_simpson(fathers))
        allinv.append(inverse_simpson([f for m,f in allkids[s]]))
        allpooled.append(inverse_simpson([i for m,f in allkids[s] for i in (m,f)]))
        d={m:contact_distribution(s,m,ids,contacts) for m in ids}
        kept=[(m,f) for m,f in pairs if d[m] is not None]
        nm=len({m for m,f in kept})
        coverage_mothers+=nm;coverage_offspring+=len(kept)
        if nm<2 or len(kept)<10:continue
        eligible_sessions+=1;cn+=len(kept);cm+=nm
        zeros+=sum(d[m][f]==0 for m,f in kept)
        co.append(observed([f for m,f in kept]))
        cu.append(expected([uniform(m,ids) for m,f in kept]))
        cc.append(expected([d[m] for m,f in kept]))
    secondary={"eligible_sessions":eligible_sessions,"all_eligible_mothers_with_outcross_samples":coverage_mothers,
               "all_eligible_outcross_offspring":coverage_offspring,"admitted_session_mothers":cm,
               "admitted_session_offspring":cn,"status":"CONTACT_COVERAGE_STOP"}
    if eligible_sessions>=12:
        secondary.update({"status":"CONTACT_PROXY_DESCRIPTIVE_COMPLETE",
            "observed":summary(co),"uniform_expected":summary(cu),"contact_expected":summary(cc),
            "observed_minus_contact_expected":summary([a-b for a,b in zip(co,cc)]),
            "observed_minus_uniform_expected":summary([a-b for a,b in zip(co,cu)]),
            "contact_minus_uniform_expected":summary([a-b for a,b in zip(cc,cu)]),
            "observed_zero_contact_assignments":zeros})
    return {"status":"PC01_ORIGINAL_SOURCE_COMPLETE","source":source,
            "independent_original_programmes":1,"sessions":16,"roster_adults":160,
            "outcross_assigned_offspring":741,"self_assigned_offspring":358,
            "primary":primary_summary(obs,exp),"outcross_sire_inverse_simpson_sample":summary(inv),
            "all_assigned_sire_inverse_simpson_sample":summary(allinv),
            "all_assigned_combined_parent_inverse_simpson_sample":summary(allpooled),
            "secondary":secondary,"population_Ne_or_Nb_estimated":False,
            "source_rows_or_individual_or_session_ids_exported":False}

def synthetic():
    assert observed(["a","a","b","b"])==1/3
    assert inverse_simpson(["a","a","b","b"])==2
    rows=[{"a":.2,"b":.8},{"a":.5,"b":.5},{"b":1.}]
    brute=statistics.mean(sum(x.get(j,0)*y.get(j,0) for j in set(x)|set(y)) for x,y in combinations(rows,2))
    assert abs(expected(rows)-brute)<1e-12
    r=["a","b","c"]
    assert abs(expected([uniform("a",r),uniform("a",r)])-.5)<1e-12
    assert abs(expected([uniform("a",r),uniform("b",r)])-.25)<1e-12
    assert contact_distribution("s","a",r,{("s","a","b"):{10:1}}) is None
    assert contact_distribution("s","a",r,{("s","a","b"):{10:1},("s","a","c"):{10:0}})=={"b":1.,"c":0.}
    assert primary_summary([.2]*16,[.1]*16)["positive_gate"]
    assert not primary_summary([.1]*16,[.2]*16)["positive_gate"]
    print("PC01_SYNTHETIC_PASS")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--self-test",action="store_true")
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    if a.self_test:synthetic();return 0
    if a.output is None:p.error("--output required")
    try:r=analyse()
    except Exception as exc:
        r={"status":"PC01_SOURCE_OR_SCHEMA_STOP","error_type":type(exc).__name__,
           "reason":str(exc)[:200],"population_Ne_or_Nb_estimated":False}
    a.output.write_text(json.dumps(r,indent=2,sort_keys=True)+"\n")
    print(json.dumps(r,sort_keys=True),flush=True)
    return 0 if r["status"]=="PC01_ORIGINAL_SOURCE_COMPLETE" else 1
if __name__=="__main__":raise SystemExit(main())
