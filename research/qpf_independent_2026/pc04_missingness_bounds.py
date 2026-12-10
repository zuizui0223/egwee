#!/usr/bin/env python3
"""PC04: bounded weighted contribution, conditional on source paternity frequencies."""
import argparse, itertools, json, math, statistics
from collections import Counter,defaultdict
from pathlib import Path
from unittest.mock import patch
import pc03_weighted_contribution as pc

def dot(x,y):return sum(a*b for a,b in zip(x,y))
def norm(x):return dot(x,x)

def vertices(roster, weights, counts):
    n=len(roster);ix={i:k for k,i in enumerate(roster)}
    assert len(ix)==n
    choices=[]
    for i in roster:
        lo,hi=weights[i];assert 0<=lo<=hi
        wopts=[lo] if lo==hi else [lo,hi]
        p=counts[i];z=sum(p.values()); assert set(p)<=set(roster)
        probs=[[p.get(f,0)/z for f in roster]] if z else [[float(f==j) for f in roster] for j in roster]
        opt=[]
        for a in wopts:
            if a==0:
                opt.append([0.]*(n+2));continue
            for q in probs:
                v=[a*((float(f==i)+q[k])/2) for k,f in enumerate(roster)]
                opt.append(v+[a*q[ix[i]],a])
        choices.append(opt)
    assert sum(weights[i][0] for i in roster)>0
    out=[]
    for combo in itertools.product(*choices):
        a=[sum(x[k] for x in combo) for k in range(n+2)]
        W=a[-1];assert W>0
        v=[x/W for x in a[:n+1]]
        assert abs(sum(v[:n])-1)<1e-10 and -1e-10<=v[n]<=1+1e-10
        out.append(v)
    return out

def eig_ne(S,s):
    a=1-S;d=s/2
    l=(a+d+math.sqrt((a-d)**2+2*S*(1-s)))/2
    assert l<1
    return 1/(2*(1-l))

def bounds(roster, weights, counts):
    V=vertices(roster,weights,counts);n=len(roster)
    vectors=[v[:n] for v in V]
    smin=max(0,min(v[-1] for v in V)-1e-10)
    smax=min(1,max(v[-1] for v in V)+1e-10)
    Shi=min(1,max(norm(v) for v in vectors)+1e-10)
    # Convex tangent certificate for minimum squared norm on convex hull.
    x=min(vectors,key=norm)[:];lb=1/n
    for it in range(20000):
        v=min(vectors,key=lambda p:dot(x,p))
        f=norm(x);g=2*(f-dot(x,v))
        lb=max(lb,f-g-1e-10)
        if f-lb<=1e-9:break
        d=[a-b for a,b in zip(v,x)];d2=norm(d)
        if d2<=1e-30:break
        alpha=max(0,min(1,g/(2*d2)))
        x=[a+alpha*b for a,b in zip(x,d)]
    f=norm(x);lb=max(lb,f-2*(f-min(dot(x,v) for v in vectors))-1e-10)
    assert lb<=f+1e-10 and f<=Shi+1e-10
    Slo=max(1/n,lb);gap=max(0.,f-Slo)
    result={"combined_D":[1/Shi,1/Slo],"selfing":[smin,smax],
            "founder_sharing_independent_draws":[Slo/2,Shi/2],
            "hypothetical_repeated_law_Ne":[eig_ne(Shi,smax),eig_ne(Slo,smin)]}
    if len(V)==1:
        exact=pc.metrics(roster,{i:weights[i][0] for i in roster},counts)
        for k,(a,b) in result.items():
            assert a-1e-8<=exact[k]<=b+1e-8
            result[k]=[exact[k],exact[k]]
    return result,{"vertices":len(V),"certificate_gap":gap,"certificate_met":gap<=1e-7,"complete":len(V)==1}

def synthetic():
    r=["a","b","c"]
    c=defaultdict(Counter,{"a":Counter(b=1),"b":Counter(a=1)})
    w={"a":(2.,2.),"b":(1.,1.),"c":(0.,3.)}
    z,d=bounds(r,w,c)
    assert d["certificate_met"]
    for i in range(21):
        t=3*i/20
        for j in range(21):
            for k in range(21-j):
                cc=defaultdict(Counter,c)
                cc["c"]=Counter(a=j,b=k,c=20-j-k)
                m=pc.metrics(r,{"a":2.,"b":1.,"c":t},cc)
                for key,(lo,hi) in z.items():
                    assert lo-1e-8<=m[key]<=hi+1e-8,(key,lo,m[key],hi)
    w["c"]=(0.,0.)
    z,d=bounds(r,w,c);assert d["complete"]
    assert all(lo==hi for lo,hi in z.values())
    print("PC04_SYNTHETIC_PASS",flush=True)

def analysis():
    raw=pc.author_bytes()
    src,sha,size=pc.code_source()
    assert sha=="a8e47abb7b2b4e7d6f85574fa6444eddd35a2bf0537592eccb4354fabb2402e9"
    assert "SR_all_fem=nbGr_viab_sum" in src and "SR_all_fem=nbGr_SR_sum" in src
    with patch.object(pc.prior,"author_bytes",return_value=raw):
        kids,selfs,contacts,source=pc.prior.load_source()
    _,main=pc.tabular(raw[pc.FILE_MAIN],("session","ID_full","poll_treat","nbGr_SR_sum","nbGr_viab_sum"))
    _,pat=pc.tabular(raw[pc.FILE_PATERNITY],("offspring_id","known_id","candidate_id"))
    assert len(main)==160 and len(pat)==1099 and len({r[0] for r in pat})==1099
    roster=defaultdict(list);t_by=defaultdict(set);weights=defaultdict(dict);mmap={}
    diag=Counter()
    for session,i,t,rs,vi in main:
        assert i not in mmap
        mmap[i]=session;roster[session].append(i);t_by[session].add(t)
        a,b=pc.number(rs),pc.number(vi)
        assert a is not None and a>=0
        if b is None and a==0:
            b=0.;diag["structural_zero_viable_weight"]+=1
        if b is None:
            diag["missing_viable_weight"]+=1;weights[session][i]=(0.,a)
        else:
            assert 0<=b<=a+1e-6;weights[session][i]=(b,b)
    assert len(roster)==16 and all(len(x)==10 for x in roster.values()) and all(len(x)==1 for x in t_by.values())
    group={s:pc.TREAT[next(iter(v))] for s,v in t_by.items()};assert Counter(group.values())==pc.EXPECTED
    counts=defaultdict(Counter);pairs=defaultdict(list)
    for _,m,f in pat:
        assert mmap[m]==mmap[f]
        counts[m][f]+=1;pairs[mmap[m]].append((m,f))
    assert sum(map(len,kids.values()))==741 and sum(selfs.values())==358
    for s in roster:
        assert Counter(x for x in pairs[s] if x[0]!=x[1])==Counter(kids[s])
        assert sum(m==f for m,f in pairs[s])==selfs[s]
        for i in roster[s]:
            lo,hi=weights[s][i]
            if lo==hi and lo>0 and not counts[i]:diag["positive_weight_no_assignment"]+=1
            assert not (hi==0 and counts[i])
    assert diag["missing_viable_weight"]==2 and diag["positive_weight_no_assignment"]==2 and diag["structural_zero_viable_weight"]==23
    rows=defaultdict(list);checks=[]
    for s in sorted(roster):
        b,d=bounds(roster[s],weights[s],counts)
        rows[group[s]].append(b);checks.append(d)
    stats={}
    for g,rr in rows.items():
        stats[g]={k:[statistics.mean(r[k][0] for r in rr),statistics.mean(r[k][1] for r in rr)] for k in rr[0]}
    contrasts={k:[stats["low"][k][0]-stats["high"][k][1],stats["low"][k][1]-stats["high"][k][0]] for k in stats["low"]}
    directions={k:("positive" if v[0]>0 else "negative" if v[1]<0 else "not_identified") for k,v in contrasts.items()}
    return {"status":"PC04_MISSINGNESS_BOUNDS_COMPLETE","PC03_status_unchanged":"PC03_COVERAGE_STOP","adults":160,"sessions":16,"assigned_offspring":1099,"group_counts":pc.EXPECTED,"diagnostics":dict(diag),"complete_sessions":sum(x["complete"] for x in checks),"max_vertices":max(x["vertices"] for x in checks),"max_certificate_gap":max(x["certificate_gap"] for x in checks),"all_certificates_met":all(x["certificate_met"] for x in checks),"group_mean_missingness_bounds":stats,"low_minus_high_missingness_bounds":contrasts,"directions_missingness_only":directions,"paternity_sampling_uncertainty_included":False,"confidence_intervals":False,"actual_Ne_or_recruited_cohort_measured":False,"source_rows_or_ids_exported":False}
def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true");p.add_argument("--output",type=Path)
    a=p.parse_args()
    if a.self_test:synthetic();return 0
    if not a.output:p.error("--output required")
    try:r=analysis()
    except Exception as e:r={"status":"PC04_STOP","error_type":type(e).__name__,"reason":str(e)[:200]}
    a.output.write_text(json.dumps(r,indent=2,sort_keys=True)+"\n")
    print(json.dumps(r,sort_keys=True),flush=True)
    return 0 if r["status"]=="PC04_MISSINGNESS_BOUNDS_COMPLETE" else 1
if __name__=="__main__":raise SystemExit(main())
