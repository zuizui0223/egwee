#!/usr/bin/env python3
"""Fixed pre-outcome ZGR01 source-specific capture allocation tests."""
import argparse, hashlib, io, json, math, zipfile
from collections import Counter, defaultdict
from datetime import date
import numpy as np
from audit_gr02c_measurement import (get, ZIP, SHA, xlsxdata, csvdata, key, plant, taxon, number, intv)
from run_gr01_repeated_date_compensation import contrast, calibrate
from audit_source_flower_availability import e

BEE={"apidae","andrenidae","colletidae","halictidae","megachilidae","melittidae","stenotritidae"}
PLANTS=("carrot","radish","sainfoin","comfrey")
def source():
    b=get(ZIP)
    assert hashlib.sha256(b).hexdigest()==SHA
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        roster={};raw=xlsxdata(z,"05_field_data/raw_sampling_data.xlsx")
        assert len(raw)==670
        for r in raw:
            k=key(r,"capture_period")
            assert k is not None and k not in roster
            d=number(r["duration_timewindow_min"]);n=intv(r["n_observers"]);eff=number(r["total_sampling_effort_min"])
            assert d is not None and n is not None and eff is not None and 0<d<=60 and n>0 and 0<eff<=d*n
            fs={}
            for p in PLANTS:
                f=intv(r["n_flowers_"+p])
                if f is not None and f>0: fs[p]=f
            roster[k]=(d,eff,fs)
        labels={}
        for r in csvdata(z,"04_taxonomic_data/taxa_checklist.csv"):
            t=taxon(r["taxon"]);assert t and t not in labels
            fam=str(r["family"]).strip().casefold(); order=str(r["order"]).strip().casefold()
            if order=="hymenoptera" and fam in BEE and not t.casefold().startswith("apis_mellifera"):
                g=0
            elif order=="diptera" and fam=="syrphidae": g=1
            else: g=None
            labels[t]=g
        assert len(labels)==167
        counts=defaultdict(lambda:defaultdict(lambda:[0,0]));c=Counter()
        for r in csvdata(z,"06_trait_data/individual_traits.csv"):
            c["individual_rows"]+=1;k=key(r,"capture_date");p=plant(r["phytometer_plant"]);t=taxon(r["taxon"])
            assert p in PLANTS and t in labels and k is not None
            if k not in roster: c["individual_no_raw_window"]+=1;continue
            if p not in roster[k][2]: c["individual_no_positive_flower"]+=1
            g=labels[t]
            if g is None: continue
            counts[k][p][g]+=1
        assert c["individual_rows"]==5794 and c["individual_no_raw_window"]==27 and c["individual_no_positive_flower"]==6
        return roster,counts,dict(c)
def design(roster):
    days=defaultdict(dict)
    for (garden,dt,w),(dur,eff,fs) in roster.items():
        if dur==60 and 1<=w<=9: days[garden,dt][w]=(eff,fs)
    return days
def support(groups):
    sets=[set(fs) for ws in groups for _,fs in ws.values()]
    return sorted(set.intersection(*sets)) if sets else []
def allocation(counts,k,ws,ps):
    v=np.array([[sum(counts[k+(w,)].get(p,[0,0])[j] for w in ws) for j in (0,1)] for p in ps],dtype=np.int64).reshape(-1,2)
    alln=np.array([sum(x[j] for w in ws for x in counts[k+(w,)].values()) for j in (0,1)])
    n=v.sum(axis=0)
    return v, bool(len(ps)>=3 and min(n)>=10 and (v.sum(axis=1)>0).sum()>=3 and min(n/alln)>=.70)
def aggregate(records,names,seed):
    groups=defaultdict(list)
    for g,vals in records:groups[g].append(vals)
    x=np.array([np.mean(v,axis=0) for _,v in sorted(groups.items())])
    rng=np.random.default_rng(seed);boot=rng.integers(len(x),size=(2000,len(x)))
    ci=np.percentile(x[boot].mean(axis=1),[2.5,97.5],axis=0)
    return {n:{"garden_mean":float(x[:,i].mean()),"garden_bootstrap_95pct":[float(ci[0,i]),float(ci[1,i])],"positive_gardens":int((x[:,i]>0).sum())} for i,n in enumerate(names)}
def z1(days,counts):
    c=Counter();rows=[]
    for k,ws in sorted(days.items()):
        c["candidate_dates"]+=1
        if len(ws)<6:c["window_stop"]+=1;continue
        ps=support([ws])
        if len(ps)<3:c["flower_stop"]+=1;continue
        a,ok=allocation(counts,k,ws,ps)
        if not ok:c["capture_coverage_stop"]+=1;continue
        rows.append((k[0],a))
    c["admitted_dates"]=len(rows);c["admitted_gardens"]=len({g for g,_ in rows})
    out={"coverage":dict(c),"effect_estimated":False,"status":"COVERAGE_STOP"}
    if c["admitted_gardens"]<12:return out
    rng=np.random.default_rng(20261206); rec=[]
    for g,a in rows:
        raw=e.jsd(a[:,0],a[:,1]);n=a.sum(axis=1)
        draws=rng.multivariate_hypergeometric(n,int(a[:,0].sum()),size=199)
        expected=float(np.mean([e.jsd(b,n-b) for b in draws]))
        rec.append((g,[raw,expected,raw-expected]))
    m=aggregate(rec,["raw_jsd","null_jsd","excess_jsd"],20261207)
    q=m["excess_jsd"];ok=q["garden_bootstrap_95pct"][0]>0 and q["positive_gardens"]/c["admitted_gardens"]>=.7
    return {**out,"status":"SUPPORTED_CAPTURE_PARTITION" if ok else "NO_SUPPORTED_PARTITION","effect_estimated":True,"metrics":m}
def z2(days,counts):
    by=defaultdict(list)
    for k in days:by[k[0]].append(k)
    c=Counter();rows=[]
    for g,ks in sorted(by.items()):
        ks=sorted(ks);i=0
        while i+1<len(ks):
            k0,k1=ks[i:i+2];c["adjacent_screened"]+=1
            gap=(date.fromisoformat(k1[1])-date.fromisoformat(k0[1])).days
            if not 1<=gap<=30:c["gap_stop"]+=1;i+=1;continue
            d0,d1=days[k0],days[k1]
            ws=sorted(w for w in d0.keys()&d1.keys() if d0[w][0]==d1[w][0])
            if len(ws)<6:c["effort_window_stop"]+=1;i+=1;continue
            ps=support([{w:d0[w] for w in ws},{w:d1[w] for w in ws}])
            if len(ps)<3:c["flower_stop"]+=1;i+=1;continue
            a,ok0=allocation(counts,k0,ws,ps);b,ok1=allocation(counts,k1,ws,ps)
            if not ok0 or not ok1:c["capture_coverage_stop"]+=1;i+=1;continue
            i+=2;c["comparable_disjoint_before_shift"]+=1
            dw=abs(a[:,0].sum()/a.sum()-b[:,0].sum()/b.sum())
            if dw<.15:c["share_shift_stop"]+=1;continue
            rows.append((g,a,b))
    c["admitted_pairs"]=len(rows);c["admitted_gardens"]=len({g for g,_,_ in rows})
    out={"coverage":dict(c),"status":"COVERAGE_STOP","effect_estimated":False}
    if c["admitted_pairs"]<12 or c["admitted_gardens"]<12:return out
    rng=np.random.default_rng(20261208);rec=[]
    for g,a,b in rows:
        ref,obs,att,dw=contrast(a,b)
        rec.append((g,[ref,obs,att,att-calibrate(a,b,rng),dw]))
    m=aggregate(rec,["fixed_reference_tv","observed_tv","attenuation","calibrated_attenuation","share_shift"],20261209)
    ok=all(m[k]["garden_bootstrap_95pct"][0]>0 and m[k]["positive_gardens"]/c["admitted_gardens"]>=.7 for k in ("attenuation","calibrated_attenuation"))
    return {**out,"status":"SUPPORTED_DESCRIPTIVE_ATTENUATION" if ok else "NO_SUPPORTED_ATTENUATION","effect_estimated":True,"metrics":m}
def test():
    ws={1:(60,{"carrot":1,"radish":2}),2:(60,{"carrot":1,"sainfoin":3})}
    assert support([ws])==["carrot"]
    k=(1,"2016-06-20");cs=defaultdict(lambda:defaultdict(lambda:[0,0]))
    cs[k+(1,)]={"carrot":[10,2],"radish":[3,10],"sainfoin":[2,4]}
    assert allocation(cs,k,[1],["carrot","radish","sainfoin"])[1]
    assert not allocation(cs,k,[1],["carrot","radish"])[1]
    assert np.isclose(contrast(np.array([[30,0],[0,10]]),np.array([[10,0],[0,30]]))[2],0)
    print("ZGR01 synthetic tests PASS")
def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true");a=p.parse_args()
    if a.self_test:test();return
    out={"status":"SOURCE_STOP","model":"ZGR01","independent_programmes":1,"raw_rows_redistributed":False,"seed_outcomes_accessed":False}
    try:
        roster,counts,c=source();days=design(roster)
        out.update(status="SOURCE_VERIFIED_CASE_STUDY",source_counts=c,full_hour_garden_dates=len(days),Z1=z1(days,counts),Z2=z2(days,counts))
    except Exception as exc:out.update(error_type=type(exc).__name__)
    with open("zgr01_aggregate.json","w") as f:json.dump(out,f,indent=2,sort_keys=True)
    print("ZGR01_RESULT "+json.dumps(out,sort_keys=True),flush=True)
    if out["status"]=="SOURCE_STOP":raise SystemExit(1)
if __name__=="__main__":main()
