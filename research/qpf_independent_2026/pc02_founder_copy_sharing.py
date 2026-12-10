#!/usr/bin/env python3
"""PC02: conditional immediate same-founder-copy probability, not population Ne."""
from collections import Counter, defaultdict
from pathlib import Path
from unittest.mock import patch
from itertools import product
import argparse, json, statistics, math
from pc01_parental_contribution import uniform, summary, primary_summary

def components(mothers, fathers):
    # Each row is a normalized parental distribution conditional on that
    # offspring's maternal identity, sampled self/outcross status, and null.
    n=len(mothers)
    if n<2 or len(fathers)!=n:raise ValueError("insufficient offspring")
    def cross(a,b):
        sa=defaultdict(float);sb=defaultdict(float);within=0.
        for x,y in zip(a,b):
            assert abs(sum(x.values())-1)<1e-10 and abs(sum(y.values())-1)<1e-10
            for k,v in x.items():sa[k]+=v
            for k,v in y.items():sb[k]+=v
            within+=sum(v*y.get(k,0.) for k,v in x.items())
        return (sum(v*sb[k] for k,v in sa.items())-within)/(8*n*(n-1))
    mm=cross(mothers,mothers);ff=cross(fathers,fathers)
    mf=cross(mothers,fathers)+cross(fathers,mothers)
    return {"MM":mm,"FF":ff,"MF_FM":mf,"C":mm+ff+mf}

def pair_values(pairs,roster):
    mothers=[{m:1.} for m,f in pairs]
    fathers=[{f:1.} for m,f in pairs]
    null=[{m:1.} if m==f else uniform(m,roster) for m,f in pairs]
    obs=components(mothers,fathers);exp=components(mothers,null)
    n=len(pairs)
    k=Counter(i for pair in pairs for i in pair)
    algebra=(sum(v*v for v in k.values())-sum(4 if m==f else 2 for m,f in pairs))/(8*n*(n-1))
    assert abs(algebra-obs["C"])<1e-12
    assert abs(obs["MM"]-exp["MM"])<1e-12
    return obs,exp

def aggregate(results):
    a=[x[0] for x in results];b=[x[1] for x in results]
    primary=primary_summary([x["C"] for x in a],[x["C"] for x in b])
    delta=[x["C"]-y["C"] for x,y in zip(a,b)]
    primary["leave_largest_delta_out_mean"]=(sum(delta)-max(delta))/(len(delta)-1)
    primary["decomposition"]={k:{"observed":summary([x[k] for x in a]),
                                  "null":summary([x[k] for x in b]),
                                  "delta":summary([x[k]-y[k] for x,y in zip(a,b)])}
                              for k in ("MM","FF","MF_FM")}
    return primary

def benchmark():
    groups={"mainland_Oshima":[.62,.79],"SC_northern":[.37,.57],"SC_southern":[.16,.25]}
    return {name:{"published_outcross_range":t,
                  "ideal_equilibrium_F_range":[(1-t[1])/(1+t[1]),(1-t[0])/(1+t[0])],
                  "ideal_Ne_over_N_range":[(1+t[0])/2,(1+t[1])/2],
                  "ideal_drift_multiplier_range":[2/(1+t[1]),2/(1+t[0])]}
             for name,t in groups.items()}

def synthetic():
    # Two unrelated outcrosses with the same sire -> one out of four
    # parent-role combinations match, then same homolog probability 1/2.
    a,b=pair_values([("a","c"),("b","c")],["a","b","c"])
    assert abs(a["C"]-.125)<1e-12
    assert abs(a["FF"]-.125)<1e-12
    a,b=pair_values([("a","a"),("a","a")],["a","b","c"])
    assert abs(a["C"]-.5)<1e-12 and abs(b["C"]-.5)<1e-12
    # Independently enumerate all possible fathers of two outcrosses and
    # one fixed selfed offspring; verify expectation and cross terms.
    pairs=[("a","b"),("b","a"),("c","c")]
    roster=["a","b","c"];obs,exp=pair_values(pairs,roster)
    draws=[pair_values([("a",f),("b",g),("c","c")],roster)[0]
           for f,g in product(["b","c"],["a","c"])]
    for key in exp:assert abs(statistics.mean(x[key] for x in draws)-exp[key])<1e-12
    # Shared paternal and maternal identities in opposite roles.
    a,b=pair_values([("a","b"),("b","a")],roster)
    assert abs(a["C"]-.25)<1e-12 and abs(a["MF_FM"]-.25)<1e-12
    assert abs(benchmark()["SC_southern"]["ideal_Ne_over_N_range"][0]-.58)<1e-12
    print("PC02_SYNTHETIC_PASS")

def analyse():
    import test_qpf007_contact_parentage_conditional_null as prior
    from audit_qpf007_partner_parentage_ids import author_bytes,tabular,FILE_MAIN,FILE_PATERNITY
    blobs=author_bytes()
    with patch.object(prior,"author_bytes",return_value=blobs):
        kids,selfs,contacts,source=prior.load_source()
    _,main=tabular(blobs[FILE_MAIN],("session","ID_full"))
    _,pat=tabular(blobs[FILE_PATERNITY],("offspring_id","known_id","candidate_id"))
    roster=defaultdict(set)
    for s,i in main:roster[s].add(i)
    assert len(roster)==16 and all(len(v)==10 for v in roster.values())
    assert set(roster)==set(kids)
    mapping={i:s for s,ids in roster.items() for i in ids}
    allkids=defaultdict(list)
    for _,m,f in pat:
        assert mapping[m]==mapping[f]
        allkids[mapping[m]].append((m,f))
    assert sum(map(len,allkids.values()))==1099
    assert sum(map(len,kids.values()))==741 and sum(selfs.values())==358
    allres=[];outres=[]
    for s in sorted(roster):
        assert Counter((m,f) for m,f in allkids[s] if m!=f)==Counter(kids[s])
        assert sum(m==f for m,f in allkids[s])==selfs[s]
        ids=sorted(roster[s])
        allres.append(pair_values(allkids[s],ids))
        outres.append(pair_values(kids[s],ids))
    a=aggregate(allres);b=aggregate(outres)
    # PC01 observed and null paternal sharing exact reproduction.
    assert abs(b["decomposition"]["FF"]["observed"]["mean"]*8-.22782555116551706)<1e-12
    assert abs(b["decomposition"]["FF"]["null"]["mean"]*8-.10150686343907897)<1e-12
    return {"status":"PC02_ORIGINAL_SOURCE_COMPLETE","source":source,
            "sessions":16,"roster_adults":160,"all_assigned":1099,"outcross":741,"self":358,
            "primary_all_sampled_offspring":a,"secondary_outcross_only":b,
            "campanula_ideal_partial_selfing_benchmark":benchmark(),
            "source_rows_or_ids_exported":False,"population_Ne_Nb_or_realized_IBD_estimated":False,
            "not_independent_of_PC01":True}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--self-test",action="store_true")
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    if a.self_test:synthetic();return 0
    if a.output is None:p.error("--output required")
    try:r=analyse()
    except Exception as e:r={"status":"PC02_SOURCE_OR_SCHEMA_STOP","error_type":type(e).__name__,"reason":str(e)[:200]}
    a.output.write_text(json.dumps(r,indent=2,sort_keys=True)+"\n")
    print(json.dumps(r,sort_keys=True),flush=True)
    return 0 if r["status"]=="PC02_ORIGINAL_SOURCE_COMPLETE" else 1
if __name__=="__main__":raise SystemExit(main())
