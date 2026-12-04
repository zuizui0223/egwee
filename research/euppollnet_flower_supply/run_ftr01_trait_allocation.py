#!/usr/bin/env python3
"""FTR01 fixed exact-source, trait-linked same-day guild allocation."""
import csv,io,re,hashlib,json,math,urllib.request,sys,zipfile
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"euppollnet_guild_partition"))
from robustness_same_day_shared_hosts import date_literal
import estimate_guild_partition as e
NHM="https://raw.githubusercontent.com/NaturalHistoryMuseum/plant-traits/4843c22bb2fc91018d9828dcddebf067c83b1097/output/raw/ocr-traits/combined.csv"
BLOB="e1cfd2d5c518c2061ec91d1a9e8b64fc7ca69389"
MIN="corolla tube min. length [cm]"
MAX="corolla tube max. length [cm]"
def download(url,limit=50_000_000):
    req=urllib.request.Request(url,headers={"User-Agent":"EGWEE-FTR01/1.0"})
    with urllib.request.urlopen(req,timeout=60) as r:b=r.read(limit+1)
    if not b or len(b)>limit:raise ValueError("SOURCE_SIZE_STOP")
    return b
def name(s):return " ".join((s or "").strip().casefold().split())
def binomial(s):return bool(re.fullmatch(r"[a-z][a-z-]+ [a-z][a-z-]+",s))
def length(s):
    m=re.fullmatch(r"\s*(\d+(?:\.\d+)?|\.\d+)\s*(cm|mm)\s*",s or "",re.I)
    if not m:return None
    x=float(m[1])*(10 if m[2].lower()=="cm" else 1)
    return x if math.isfinite(x) else None
def trait_table():
    b=download(NHM)
    assert len(b)==17279412
    assert hashlib.sha1(("blob "+str(len(b))+"\0").encode()+b).hexdigest()==BLOB
    r=csv.DictReader(io.StringIO(b.decode("utf-8-sig"),newline=""));assert {"taxon",MIN,MAX}<=set(r.fieldnames)
    n=Counter();t={};seen=Counter()
    for row in r:
        n["rows"]+=1;s=name(row["taxon"])
        if not binomial(s):continue
        seen[s]+=1
        a,c=length(row[MIN]),length(row[MAX])
        if row[MIN] or row[MAX]:n["any_length_string_binomial"]+=1
        if a is not None and c is not None and 0<=a<=c and a+c>0:
            n["valid_positive_length_rows"]+=1;t[s]=(a+c)/2
    t={s:x for s,x in t.items() if seen[s]==1}
    n["unique_binomial_traits"]=len(t)
    n["duplicate_binomial_names"]=sum(v>1 for v in seen.values())
    return t,dict(n),hashlib.sha256(b).hexdigest()
def harvest():
    groups=defaultdict(lambda:{"plants":defaultdict(lambda:[0,0]),"methods":set()})
    families=defaultdict(set);n=Counter()
    for r in e.source_rows():
        n["source_rows"]+=1;study=r["Study_id"].strip();net=r["Network_id"].strip();dt=date_literal(r["Date"] or "")
        if not study or not net or not dt:continue
        k=(e.programme_of(study),study,net,dt)
        groups[k]["methods"].add(r["Sampling_method"].strip())
        g=e.category(r);p=(r["Plant_accepted_name"] or "").strip()
        if g is None or name(p) in ("","na","null","nan","unknown"):continue
        assert r["Interaction"].strip() in ("1","1.0")
        groups[k]["plants"][p][0 if g=="bee" else 1]+=1
        fam=name(r.get("Plant_family"))
        if fam not in ("","na","null","nan","unknown"):families[name(p)].add(fam)
    assert n["source_rows"]==623476 and len(groups)==6203
    orig={}
    for k,v in groups.items():
        if len(v["methods"])!=1 or "" in v["methods"]:continue
        p=v["plants"];s=np.array(list(p.values())).sum(axis=0) if p else [0,0]
        if len(p)>=3 and min(s)>=10:orig[k]=p
    assert len(orig)==569 and len({k[0] for k in orig})==42
    return orig,{p:next(iter(f)) for p,f in families.items() if len(f)==1}
def auc(b,h,x):
    b=np.asarray(b,float);h=np.asarray(h,float);x=np.asarray(x,float)
    assert b.sum()>0 and h.sum()>0
    kernel=(x[:,None]>x[None,:]).astype(float)+.5*(x[:,None]==x[None,:])
    return float(b@kernel@h/(b.sum()*h.sum()))
def summarize(records,seed):
    groups=defaultdict(list);species=set()
    for k,score,ps in records:
        groups[k[0]].append(score);species.update(ps)
    out={"dates":len(records),"programmes":len(groups),"species":len(species),"effect_estimated":False,"status":"COVERAGE_STOP"}
    if len(records)<20 or len(groups)<10 or len(species)<20:return out
    a=np.array([np.mean(v) for _,v in sorted(groups.items())]);rng=np.random.default_rng(seed)
    ci=np.percentile(a[rng.integers(len(a),size=(2000,len(a)))].mean(1),[2.5,97.5])
    wins=int((a>.5+1e-12).sum())
    return {**out,"effect_estimated":True,"status":"SUPPORTED_LONGER_TUBE_BEE_ALLOCATION" if ci[0]>.5 and wins/len(a)>=.7 else "NO_SUPPORTED_DIRECTION","programme_mean_auc":float(a.mean()),"programme_bootstrap_95pct":[float(v) for v in ci],"positive_programmes":wins}
def run():
    traits,coverage,sha=trait_table();groups,families=harvest();audit=Counter();records=[];within=[]
    all_plants=set();known_plants=set();original=np.zeros(2,dtype=int);matched=np.zeros(2,dtype=int)
    fams=set();nf=0
    for k,raw in sorted(groups.items()):
        p=defaultdict(lambda:[0,0])
        for label,v in raw.items():
            s=name(label);p[s][0]+=v[0];p[s][1]+=v[1]
        all_plants.update(p);ps=sorted(s for s in p if s in traits);known_plants.update(ps)
        denom=np.array(list(p.values())).sum(axis=0);original+=denom
        a=np.array([p[s] for s in ps],dtype=int).reshape(-1,2);n=a.sum(axis=0);matched+=n
        if len(ps)<3 or len({traits[s] for s in ps})<2:audit["trait_support_stop"]+=1;continue
        if min(n)<10 or min(n/denom)<.5:audit["capture_coverage_stop"]+=1;continue
        records.append((k,auc(a[:,0],a[:,1],[traits[s] for s in ps]),ps))
        by=defaultdict(list)
        for s in ps:
            if s in families:by[families[s]].append(s)
        vals=[];sp=[]
        for f,ss in sorted(by.items()):
            if len(ss)<2 or len({traits[s] for s in ss})<2:continue
            v=np.array([p[s] for s in ss]);n=v.sum(axis=0)
            if min(n)<5:continue
            vals.append(auc(v[:,0],v[:,1],[traits[s] for s in ss]));sp+=ss;fams.add(f);nf+=1
        if vals:within.append((k,float(np.mean(vals)),sp))
    return {"status":"FTR01_COMPLETED","trait_sha256":sha,"trait_coverage":coverage,"original_dates":569,"original_programmes":42,"source_plant_labels_normalized":len(all_plants),"trait_matched_plant_labels":len(known_plants),"source_guild_totals":original.tolist(),"trait_matched_guild_totals":matched.tolist(),"eligibility_exclusions":dict(audit),"primary":summarize(records,20261211),"family_stratified":{**summarize(within,20261212),"date_family_strata":nf,"families":len(fams)},"raw_rows_redistributed":False,"functional_reproduction_estimated":False}
def test():
    assert length("1.5 cm")==15 and length("3 mm")==3 and length("1 cm, 2 cm") is None and length("") is None
    assert auc([0,10],[10,0],[1,2])==1
    assert auc([10,0],[0,10],[1,2])==0
    assert auc([1,1],[1,1],[1,2])==.5
if __name__=="__main__":
    test()
    try:o=run()
    except Exception as ex:o={"status":"SOURCE_STOP","error_type":type(ex).__name__}
    with open("ftr01_aggregate.json","w") as f:json.dump(o,f,sort_keys=True,indent=2)
    print("FTR01_RESULT "+json.dumps(o,sort_keys=True),flush=True)
    if o["status"]=="SOURCE_STOP":raise SystemExit(1)
