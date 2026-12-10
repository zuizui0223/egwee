#!/usr/bin/env python3
"""CM04B — molecular sharing within and across sampled maternal families."""
import argparse,csv,hashlib,io,json,math,random,statistics
from collections import Counter,defaultdict
from itertools import combinations
from pathlib import Path
import openpyxl
import cm04a_mating_source as ms
from cm03a_pollen_source import load_source as pollen_source
from cm03b_pollen_transfer import predict, compare_loss
SHA="cbdc0d485b831899663477970e2db6566ef1509455d60e1b9de64a332fa6c4e4"
POLL_SHA="b81b77248b75330049e1ddd8ae026db127f838e979620a0415a5addb9a7e8f27"
LOCI=("Blue120","Green528","Yellow723","Yellow885","Blue568","Green139","Red158")
MISSING={"","na","nan","n/a","0","-9","-999"}
def ck(x,msg):
    if not x:raise ValueError(msg)
def mean(x):return statistics.mean(x)
def stat(x):return {"mean":mean(x),"SD":statistics.stdev(x),"range":[min(x),max(x)]}
def dot(a,b):return sum(x*b.get(k,0.) for k,x in a.items())
def q_mean(vs):
    out=defaultdict(float)
    for v in vs:
        for k,x in v.items():out[k]+=x/len(vs)
    return dict(out)
def marker(x):
    vals=[]
    for s in x:
        s=s.strip()
        if s.casefold() in MISSING:return None
        try:z=float(s)
        except ValueError:raise ValueError("unrecognized allele token")
        if not math.isfinite(z) or not z.is_integer() or z<=0:raise ValueError("invalid fragment-size token")
        vals.append(int(z))
    return {a:n/4 for a,n in Counter(vals).items()}
def family_locus(by):
    fam=[vs for vs in by.values() if len(vs)>=2]
    if len(fam)<5:raise ValueError("fewer than five eligible families at a population-locus")
    W=mean([mean([dot(a,b) for a,b in combinations(vs,2)]) for vs in fam])
    qs=[q_mean(vs) for vs in fam]
    B=mean([dot(a,b) for a,b in combinations(qs,2)])
    ck(0<=W<=1+1e-12 and 0<=B<=1+1e-12,"identity outside unit interval")
    return W,B,len(fam),sum(len(x) for x in fam)
def synthetic():
    assert marker(["100"]*4)=={100:1.}
    assert marker(["100","101","101","102"])=={100:.25,101:.5,102:.25}
    assert marker(["100","NA","100","100"]) is None
    a={i:[{i:1.},{i:1.}] for i in range(5)}
    assert family_locus(a)==(1.,0.,5,10)
    b={i:[{1:1.},{2:1.}] for i in range(5)}
    assert family_locus(b)==(0.,.5,5,10)
    print("CM04B_SYNTHETIC_PASS",flush=True)
def analyze():
    m=ms.source();f=next(f for f in m["files"] if f["key"]=="microsatellite genotypes.csv")
    b=ms.raw(f);ck(hashlib.sha256(b).hexdigest()==SHA,"genotype bytes mismatch")
    reader=csv.DictReader(io.StringIO(b.decode("utf-8-sig"),newline=""))
    cols=["Pop","Mom","ID"]+[f"{l}.{j}.size" for l in LOCI for j in range(1,5)]
    ck(all(reader.fieldnames.count(k)==1 for k in cols),"missing or duplicate source field")
    records=list(reader);ck(len(records)==1755,"unexpected genotype row count")
    keys=[tuple(r[k].strip() for k in ("Pop","Mom","ID")) for r in records]
    ck(all(all(k and k.casefold() not in MISSING for k in key) for key in keys),"missing biological key")
    ck(len(set(keys))==len(keys),"repeated composite offspring key; no deduplication")
    ck(len({k[:2] for k in keys})==337 and len({k[0] for k in keys})==23,"population/family frame mismatch")
    by=defaultdict(lambda:defaultdict(lambda:defaultdict(list)));missing=Counter()
    for r,(p,m,i) in zip(records,keys):
        for l in LOCI:
            z=marker([r[f"{l}.{j}.size"] for j in range(1,5)])
            if z is None:missing[l]+=1
            else:by[p][l][m].append(z)
    coverage={"raw_rows":len(records),"unique_composite_offspring_keys":len(set(keys)),
              "families":337,"populations":23,"invalid_or_incomplete_individual_locus":dict(missing)}
    metrics={};eligible_families=[];eligible_offspring=[]
    for p in sorted({k[0] for k in keys}):
        tmp=[]
        for l in LOCI:
            v=family_locus(by[p][l]);tmp.append(v);eligible_families.append(v[2]);eligible_offspring.append(v[3])
        W=mean([x[0] for x in tmp]);B=mean([x[1] for x in tmp])
        metrics[p]={"within":W,"between":B,"y":W-B}
    coverage.update(population_locus_cells=len(eligible_families),eligible_family_range=[min(eligible_families),max(eligible_families)],
                    eligible_offspring_range=[min(eligible_offspring),max(eligible_offspring)])
    pb,_=pollen_source();ck(hashlib.sha256(pb).hexdigest()==POLL_SHA,"pollination bytes mismatch")
    w=openpyxl.load_workbook(io.BytesIO(pb),read_only=True,data_only=True)
    it=iter(w["PopVis Rates_ PL_Depletion"].values);h=next(it)
    rows=[dict(zip(h,r)) for r in it if r[0] is not None]
    gn={ms.norm(p):p for p in metrics}
    pn=[ms.norm(str(r["Population"]).strip()) for r in rows]
    ck(len(rows)==len(set(pn))==len(gn)==23 and set(pn)==set(gn),"nonbijective population join")
    out=[]
    for r,p in zip(rows,pn):
        a=[float(r[k]) for k in ("Bumblebee Rate","Megachile Rate","Small Rate")]
        V=sum(a);lat=float(r["Latitude"]);lon=float(r["Longitude"])
        ck(all(math.isfinite(x) for x in a+[lat,lon]) and min(a)>=0 and V>0,"invalid rates/geography")
        out.append({**metrics[gn[p]],"lat":lat,"lon":lon,"V":V,"B_fraction":a[0]/V})
    spec={"mean":[],"visits_only":["V"],"M0_geo_visits":["lat","lon","V"],"M1_add_B_fraction":["lat","lon","V","B_fraction"]}
    loss={k:[] for k in spec}
    for i,r in enumerate(out):
        tr=out[:i]+out[i+1:]
        for k,s in spec.items():loss[k].append((r["y"]-predict(tr,r,s))**2)
    primary=compare_loss(loss["M0_geo_visits"],loss["M1_add_B_fraction"])
    primary["frozen_positive_gate"]=primary["mean_gain"]>0 and primary["positive_folds"]>=16 and primary["fixed_fold_bootstrap_95"][0]>0
    return {"status":"CM04B_ORIGINAL_SOURCE_COMPLETE","coverage":coverage,"normalized_population_join":23,
            "within_family_IIS":stat([r["within"] for r in out]),"between_family_IIS":stat([r["between"] for r in out]),
            "within_minus_between_IIS":stat([r["y"] for r in out]),"populations_positive_excess":sum(r["y"]>0 for r in out),
            "correlation_excess_B_fraction":statistics.correlation([r["y"] for r in out],[r["B_fraction"] for r in out]),
            "correlation_excess_total_visits":statistics.correlation([r["y"] for r in out],[r["V"] for r in out]),
            "prediction":{"MSE":{k:mean(v) for k,v in loss.items()},"primary":primary,
                         "secondary_vs_mean":{k:compare_loss(loss["mean"],v) for k,v in loss.items() if k!="mean"}},
            "published_t_autonomy_join_status":"STOP_APPENDIX_ACCESS_AND_AUTONOMY_SOURCE",
            "actual_t_or_Ne_estimated":False,"raw_rows_or_population_ids_exported":False}
def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true");p.add_argument("--output",type=Path)
    a=p.parse_args()
    if a.self_test:synthetic();return 0
    if a.output is None:p.error("--output required")
    try:r=analyze()
    except Exception as e:r={"status":"CM04B_SOURCE_OR_COVERAGE_STOP","reason":type(e).__name__+": "+str(e)[:220],"effect_computed":False}
    a.output.write_text(json.dumps(r,sort_keys=True,indent=2)+"\n");print(json.dumps(r,sort_keys=True),flush=True)
    return 0 if r["status"]=="CM04B_ORIGINAL_SOURCE_COMPLETE" else 1
if __name__=="__main__":raise SystemExit(main())
