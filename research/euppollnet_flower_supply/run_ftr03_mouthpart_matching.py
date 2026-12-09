#!/usr/bin/env python3
"""FTR03 direct trait source, local fixed-margin matching, aggregate only."""
import hashlib,io,json,math,zipfile
from collections import Counter,defaultdict
import numpy as np
from audit_gr02c_measurement import get,ZIP,SHA,xlsxdata,csvdata,key,plant,taxon,number,intv
from run_ftr01_trait_allocation import name,binomial,harvest,e,date_literal
from run_ftr02_curated_traits import curated,rank
BEE={"apidae","andrenidae","colletidae","halictidae","megachilidae","melittidae","stenotritidae"}
G=("bee","syrphid")
def traits():
    b=get(ZIP);assert hashlib.sha256(b).hexdigest()==SHA
    pool=defaultdict(list);coverage=Counter();guilds={}
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        roster={}
        for r in xlsxdata(z,"05_field_data/raw_sampling_data.xlsx"):
            k=key(r,"capture_period");assert k and k not in roster
            d=number(r["duration_timewindow_min"]);n=intv(r["n_observers"]);ef=number(r["total_sampling_effort_min"])
            assert d is not None and n is not None and ef is not None and 0<d<=60 and n>0 and 0<ef<=d*n
            roster[k]={p for p in ("carrot","radish","sainfoin","comfrey") if (intv(r["n_flowers_"+p]) or 0)>0}
        assert len(roster)==670
        for r in csvdata(z,"04_taxonomic_data/taxa_checklist.csv"):
            t=taxon(r["taxon"]);f=name(r["family"]);o=name(r["order"])
            assert t not in guilds
            guilds[t]="bee" if f in BEE and o=="hymenoptera" and name(r["taxon"])!="apis mellifera" else "syrphid" if f=="syrphidae" and o=="diptera" else None
        assert len(guilds)==167
        for r in csvdata(z,"06_trait_data/individual_traits.csv"):
            coverage["source_rows"]+=1;k=key(r,"capture_date");p=plant(r["phytometer_plant"]);t=taxon(r["taxon"])
            assert t in guilds and k and p
            if k not in roster:coverage["outside_roster"]+=1;continue
            if p not in roster[k]:coverage["no_positive_flower"]+=1;continue
            g=guilds[t]
            if g not in G:continue
            coverage[g+"_roster_focal"]+=1
            if intv(r["adult"])!=1 or intv(r["nectar_robber"])!=0:continue
            s=name(r["taxon"])
            if not binomial(s):coverage[g+"_nonbinomial"]+=1;continue
            vals=[number(r[x]) for x in (("proboscis_length",) if g=="bee" else ("labellum_lenght","prementum_length","fulcrum_length"))]
            if any(x is None or x<=0 for x in vals):coverage[g+"_invalid_length"]+=1;continue
            pool[g,s].append(float(sum(vals)));coverage[g+"_measured"]+=1
        assert coverage["source_rows"]==5794 and coverage["outside_roster"]==27 and coverage["no_positive_flower"]==6
    table={g:{s:float(np.median(v)) for (q,s),v in pool.items() if q==g and len(v)>=3} for g in G}
    for g in G:
        coverage[g+"_species_any"]=sum(q==g for q,s in pool)
        coverage[g+"_species_min3"]=len(table[g])
    return table,dict(coverage)
def events(original):
    groups=defaultdict(Counter);counts=Counter()
    for r in e.source_rows():
        counts["rows"]+=1
        st=r["Study_id"].strip();net=r["Network_id"].strip();dt=date_literal(r["Date"] or "")
        k=(e.programme_of(st),st,net,dt)
        if k not in original:continue
        if any(x in st.casefold() for x in ("chacko","frey")):counts["potential_source_overlap_excluded"]+=1;continue
        g=e.category(r);p=name(r["Plant_accepted_name"]);s=name(r["Pollinator_accepted_name"])
        if g not in G or p in ("","na","null","nan","unknown"):continue
        assert r["Interaction"].strip() in ("1","1.0")
        groups[k,g][p,s]+=1
    assert counts["rows"]==623476
    return groups,dict(counts)
def eligibility(v,pt,mt,minn,minp,mins):
    den=sum(v.values())
    keep=[(p,s,n) for (p,s),n in sorted(v.items()) if p in pt and s in mt]
    n=sum(x[2] for x in keep);ps={p for p,s,c in keep};ss={s for p,s,c in keep}
    if n<minn or n/den<.5 or len(ps)<minp or len(ss)<mins or len({pt[p] for p in ps})<2 or len({mt[s] for s in ss})<2:return None
    return keep,ps,ss,n
def score(keep,pt,mt,rng):
    a=rank(np.repeat([pt[p] for p,s,n in keep],[n for p,s,n in keep]))
    b=rank(np.repeat([mt[s] for p,s,n in keep],[n for p,s,n in keep]))
    a=(a-a.mean())/a.std();b=(b-b.mean())/b.std()
    obs=float(np.mean(a*b))
    null=float(np.mean([np.mean(a*rng.permutation(b)) for _ in range(199)]))
    return np.array([obs,null,obs-null])
def summarize(rows,pt,mt,seed,audit):
    # rows: (date, list of admitted strata), one group or several genera
    flat=[x for k,l in rows for x in l]
    progs={k[0] for k,l in rows};ps={p for x in flat for p in x[1]};ss={s for x in flat for s in x[2]}
    o={"dates":len(rows),"strata":len(flat),"programmes":len(progs),"plants":len(ps),"visitors":len(ss),"records":sum(x[3] for x in flat),"exclusions":dict(audit),"status":"COVERAGE_STOP","effect_estimated":False}
    if len(flat)<20 or len(progs)<10 or len(ps)<15 or len(ss)<10:return o
    rng=np.random.default_rng(seed);by=defaultdict(list)
    for k,l in rows:by[k[0]].append(np.mean([score(x[0],pt,mt,rng) for x in l],0))
    a=np.array([np.mean(v,axis=0) for _,v in sorted(by.items())])
    boot=np.random.default_rng(seed+100);ci=np.percentile(a[boot.integers(len(a),size=(2000,len(a)))].mean(1),[2.5,97.5],axis=0)
    wins=int((a[:,2]>0).sum());m=a.mean(0)
    return {**o,"status":"SUPPORTED_WITHIN_GROUP_MATCHING" if ci[0,2]>0 and wins/len(a)>=.7 else "NO_SUPPORTED_MATCHING","effect_estimated":True,"mean_observed_spearman":float(m[0]),"mean_null":float(m[1]),"mean_excess":float(m[2]),"excess_programme_ci":[float(v) for v in ci[:,2]],"positive_programmes":wins}
def run():
    mt,ta=traits();pt,pa=curated();original,_=harvest();groups,ea=events(original)
    out={"status":"FTR03_COMPLETED","trait_coverage":ta,"curated_coverage":pa,"events_audit":ea,"raw_rows_redistributed":False}
    for i,g in enumerate(G):
        rows=[];within=[];ex=Counter();ex2=Counter();allsp=set();matched=set();alln=0;matchn=0
        for (k,q),v in sorted(groups.items()):
            if q!=g:continue
            alln+=sum(v.values());allsp.update(s for p,s in v if binomial(s))
            matched.update(s for p,s in v if s in mt[g]);matchn+=sum(n for (p,s),n in v.items() if p in pt and s in mt[g])
            a=eligibility(v,pt,mt[g],20,3,3)
            if a is None:ex["coverage_stop"]+=1;continue
            rows.append((k,[a]));by=defaultdict(Counter)
            for (p,s),n in v.items():
                if binomial(s):by[s.split()[0]][p,s]+=n
            ok=[]
            for genus,z in sorted(by.items()):
                b=eligibility(z,pt,mt[g],10,2,2)
                if b is None:ex2["genus_coverage_stop"]+=1
                else:ok.append(b)
            if ok:within.append((k,ok))
        out[g]={"original_records":alln,"all_binomial_visitors":len(allsp),"matched_visitor_species":len(matched),"joint_trait_records":matchn,"primary":summarize(rows,pt,mt[g],20261220+i*2,ex),"within_genus":summarize(within,pt,mt[g],20261221+i*2,ex2)}
    return out
def test():
    p={"a":1,"b":2};s={"x":1,"y":2}
    v=Counter({("a","x"):10,("b","y"):10});a=eligibility(v,p,s,10,2,2)
    assert a is not None and abs(score(a[0],p,s,np.random.default_rng(1))[0]-1)<1e-12
    assert eligibility(v,p,s,20,3,2) is None
    print("FTR03 synthetic PASS")
if __name__=="__main__":
    test()
    try:o=run()
    except Exception as ex:o={"status":"SOURCE_STOP","error_type":type(ex).__name__}
    with open("ftr03_aggregate.json","w") as f:json.dump(o,f,indent=2,sort_keys=True)
    print("FTR03_RESULT "+json.dumps(o,sort_keys=True),flush=True)
    if o["status"]=="SOURCE_STOP":raise SystemExit(1)
