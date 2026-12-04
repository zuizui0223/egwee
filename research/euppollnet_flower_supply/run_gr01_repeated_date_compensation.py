#!/usr/bin/env python3
"""GR01 frozen exploratory paired-date allocation diagnostic; aggregate output only."""
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation
import argparse, json, math
from pathlib import Path
import numpy as np
from estimate_recorded_supply_deviation import source_data
from audit_source_flower_availability import count_rows, e, int_code, norm, is_real, ymd, interaction_date

def coordinate(r):
    try:
        x,y=Decimal(r["Latitude"].strip()),Decimal(r["Longitude"].strip())
        if x.is_finite() and y.is_finite() and abs(x)<=90 and abs(y)<=180:
            return (x,y)
    except (InvalidOperation, AttributeError, KeyError):
        pass
    return None

def reconstruct():
    net,ev,all_day,eligible=source_data()
    f=defaultdict(lambda:{"units":set(),"sites":set(),"rows":[]})
    for r in count_rows():
        dt=ymd(r["Year"],r["Month"],r["Day"])
        yr=int_code(r["Year"]); merge=norm(r["Flower_data_merger"])
        if dt is None or yr is None or not is_real(merge): continue
        k=(r["Study_id"].strip(),r["Network_id"].strip(),yr,merge,dt)
        if k not in ev or k[:3] not in eligible: continue
        z=f[k]; z["units"].add(norm(r["Units"]))
        site=norm(r["Site_id"]); z["sites"].add(site if is_real(site) else None)
        plant=norm(r["Plant_species"])
        try: v=float(r["Flower_count"])
        except (TypeError,ValueError): continue
        if is_real(plant) and math.isfinite(v) and v>0: z["rows"].append((plant,v))
    days=defaultdict(lambda:{"units":set(),"sites":set(),"visit":defaultdict(lambda:[0,0]),"flowers":defaultdict(float)})
    for k,vs in ev.items():
        if k not in f: continue
        dk=k[:3]+(k[4],); z=days[dk]; z["units"].update(f[k]["units"]); z["sites"].update(f[k]["sites"])
        for p,v in vs.items():
            z["visit"][p][0]+=v[0]; z["visit"][p][1]+=v[1]
        ng=net[k[:3]]
        for p,v in f[k]["rows"]:
            if p in ng["acc"]: mapped=p
            elif len(ng["orig"].get(p,set()))==1: mapped=next(iter(ng["orig"][p]))
            else: continue
            z["flowers"][mapped]+=v
    assert len(days)==583, "source date crosswalk drift"
    kept={}
    for k,z in sorted(days.items()):
        if len(z["units"])!=1 or "" in z["units"]: continue
        plants=sorted(z["flowers"])
        counts=np.array([z["visit"].get(p,[0,0]) for p in plants],dtype=int).reshape(-1,2)
        if len(plants)<3 or (counts.sum(axis=1)>0).sum()<3: continue
        totals=counts.sum(axis=0)
        if min(totals)<10 or min(totals/np.array(all_day[k]))<.70: continue
        kept[k]=z
    assert len(kept)==213 and len({e.programme_of(k[0]) for k in kept})==18, "original cohort drift"
    loc=defaultdict(set)
    n=0
    for r in e.source_rows():
        n+=1
        study=r["Study_id"].strip(); network=r["Network_id"].strip()
        dt=interaction_date(r["Date"] or ""); yr=e.year_of(r["Date"] or "")
        k=(study,network,yr,dt)
        if k in kept: loc[k].add(coordinate(r))
    assert n==e.EXPECTED_ROWS, "original interaction count drift"
    return kept,loc,all_day

def pair_days(kept,loc,all_day):
    groups=defaultdict(list)
    for k in kept: groups[k[:3]].append(k)
    audit=Counter({"cohort_dates":len(kept),"cohort_networks":len(groups),"cohort_programmes":len({e.programme_of(k[0]) for k in kept})})
    audit["networks_two_or_more_eligible_dates"]=sum(len(v)>=2 for v in groups.values())
    pairs=[]
    for nk,keys in sorted(groups.items()):
        keys=sorted(keys); i=0
        while i+1<len(keys):
            k0,k1=keys[i:i+2]; z0,z1=kept[k0],kept[k1]
            gap=(date.fromisoformat(k1[3])-date.fromisoformat(k0[3])).days
            audit["adjacent_pairs_screened"]+=1
            if not 1<=gap<=30: audit["gap_stop"]+=1; i+=1; continue
            if len(loc[k0])!=1 or None in loc[k0] or loc[k0]!=loc[k1]:
                audit["location_stop"]+=1; i+=1; continue
            if not z0["sites"] or None in z0["sites"] or z0["sites"]!=z1["sites"]:
                audit["flower_site_roster_stop"]+=1; i+=1; continue
            if z0["units"]!=z1["units"]: audit["flower_unit_stop"]+=1; i+=1; continue
            plants=sorted(z0["flowers"].keys() & z1["flowers"].keys())
            if len(plants)<3: audit["common_bloom_stop"]+=1; i+=1; continue
            a,b=[np.array([z["visit"].get(p,[0,0]) for p in plants],dtype=np.int64) for z in (z0,z1)]
            if any(min(v.sum(axis=0))<10 or min(v.sum(axis=0)/np.array(all_day[k]))<.70 or (v.sum(axis=1)>0).sum()<3 for v,k in ((a,k0),(b,k1))):
                audit["common_visit_coverage_stop"]+=1; i+=1; continue
            # Lock the disjoint pair before share-shift selection; no reuse of low-shift dates.
            i+=2; audit["comparable_disjoint_pairs_before_shift"]+=1
            w0=a[:,0].sum()/a.sum(); w1=b[:,0].sum()/b.sum()
            if abs(w1-w0)<.15: audit["share_shift_stop"]+=1; continue
            f0=np.array([z0["flowers"][p] for p in plants]); f1=np.array([z1["flowers"][p] for p in plants])
            pairs.append((e.programme_of(nk[0]),nk,a,b,f0,f1))
    audit["admitted_pairs"]=len(pairs); audit["admitted_networks"]=len({p[1] for p in pairs}); audit["admitted_programmes"]=len({p[0] for p in pairs})
    return pairs,dict(audit)

def tv(a,b): return float(np.abs(a/a.sum()-b/b.sum()).sum()/2)

def contrast(a,b):
    dw=abs(a[:,0].sum()/a.sum()-b[:,0].sum()/b.sum())
    ref=dw*(tv(a[:,0],a[:,1])+tv(b[:,0],b[:,1]))/2
    obs=tv(a.sum(axis=1),b.sum(axis=1))
    return ref,obs,ref-obs,dw

def calibrate(a,b,rng):
    pooled=a+b; vals=[]
    for _ in range(10000):
        aa=np.column_stack([rng.multivariate_hypergeometric(pooled[:,j],int(a[:,j].sum())) for j in range(2)])
        bb=pooled-aa
        if (aa.sum(axis=1)>0).sum()<3 or (bb.sum(axis=1)>0).sum()<3: continue
        vals.append(contrast(aa,bb)[2])
        if len(vals)==199: return float(np.mean(vals))
    raise ValueError("CONDITIONAL_NULL_SUPPORT_STOP")

def summary(pairs):
    rng=np.random.default_rng(20261204); bynet=defaultdict(list)
    for prog,nk,a,b,f0,f1 in pairs:
        ref,obs,atten,dw=contrast(a,b); null=calibrate(a,b,rng)
        bynet[(prog,nk)].append([ref,obs,atten,atten-null,dw,tv(f0,f1)])
    byprog=defaultdict(list)
    for (prog,nk),v in bynet.items(): byprog[prog].append(np.mean(v,axis=0))
    x=np.array([np.mean(v,axis=0) for _,v in sorted(byprog.items())])
    boot=np.random.default_rng(20261205).integers(len(x),size=(2000,len(x)))
    ci=np.percentile(x[boot].mean(axis=1),[2.5,97.5],axis=0)
    pos=(x>0).mean(axis=0)
    labels=["fixed_mixture_reference_tv","observed_allocation_tv","attenuation","null_calibrated_attenuation","absolute_share_shift","recorded_flower_composition_tv"]
    metrics={l:{"programme_mean":float(x[:,i].mean()),"programme_bootstrap_95pct":[float(ci[0,i]),float(ci[1,i])],"programme_positive_fraction":float(pos[i])} for i,l in enumerate(labels)}
    supported=all(ci[0,j]>0 and pos[j]>=.7 for j in (2,3))
    return metrics,bool(supported)

def test():
    a=np.array([[30,0],[0,10],[0,0]])
    b=np.array([[10,0],[0,30],[0,0]])
    ref,obs,dw,_=contrast(a,b)
    assert np.isclose(ref,.5) and np.isclose(obs,.5) and np.isclose(dw,0)
    c=np.array([[10,20],[0,10],[0,0]])
    assert contrast(a,c)[2]>0
    assert np.allclose(contrast(a,c),contrast(c,a))
    a=np.array([[10,3],[4,7],[3,8]])
    b=np.array([[3,8],[6,4],[3,5]])
    assert math.isfinite(calibrate(a,b,np.random.default_rng(4)))
    print("GR01 synthetic invariants PASS")

def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true");p.add_argument("--output",type=Path)
    args=p.parse_args()
    if args.self_test: test(); return
    if args.output is None: p.error("--output required")
    out={"status":"SOURCE_STOP","effect_estimated":False,"raw_rows_redistributed":False,"effort_identifiable":False}
    try:
        kept,loc,all_day=reconstruct(); pairs,audit=pair_days(kept,loc,all_day);out["coverage"]=audit
        if len(pairs)<20 or audit["admitted_programmes"]<5:
            out["status"]="COVERAGE_STOP"
        else:
            metrics,supported=summary(pairs)
            out.update(status="SUPPORTED_DESCRIPTIVE_ATTENUATION" if supported else "NO_SUPPORTED_ATTENUATION",effect_estimated=True,metrics=metrics)
    except Exception as exc:
        out["reason_type"]=type(exc).__name__
        # Avoid printing unexpected source values or row labels.
    args.output.write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
    print("GR01_RESULT "+json.dumps(out,sort_keys=True),flush=True)
    if out["status"]=="SOURCE_STOP": raise SystemExit(1)
if __name__=="__main__": main()
