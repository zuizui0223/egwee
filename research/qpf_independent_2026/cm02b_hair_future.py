#!/usr/bin/env python3
"""CM02B: population-heldout prediction of future-only morphological proxy."""
import argparse, hashlib, io, json, math, random, statistics
from pathlib import Path
import openpyxl
from cm02a_hair_source import load,raw
SHA="a64247e7146c2801418c9868215a5e24000fa62958877dd081650c4ebbba0e8c"
TIMES=(0,6,9,21)
def mean(x):return statistics.mean(x)
def sd(x):return statistics.stdev(x)
def timeavg(vals,times):
    return sum((b-a)*(vals[a]+vals[b])/2 for a,b in zip(times[:-1],times[1:]))/(times[-1]-times[0])
def ridge(train,test,keys):
    ys=[r["y"] for r in train];ym=mean(ys)
    if not keys:return ym
    cols=[[r[k] for r in train] for k in keys]
    ms=[mean(c) for c in cols];ss=[statistics.pstdev(c) for c in cols]
    if any(x==0 for x in ss):raise ValueError("zero training predictor variance")
    z=[[ (v-m)/s for v in c] for c,m,s in zip(cols,ms,ss)]
    a=[[sum(x*y for x,y in zip(u,v))+(i==j) for j,v in enumerate(z)] for i,u in enumerate(z)]
    b=[sum(x*(y-ym) for x,y in zip(u,ys)) for u in z]
    if len(keys)==1:beta=[b[0]/a[0][0]]
    elif len(keys)==2:
        det=a[0][0]*a[1][1]-a[0][1]*a[1][0]
        assert det>0
        beta=[(a[1][1]*b[0]-a[0][1]*b[1])/det,(a[0][0]*b[1]-a[1][0]*b[0])/det]
    else:raise ValueError("unexpected predictors")
    # independent normal equation residual
    assert max(abs(sum(a[i][j]*beta[j] for j in range(len(beta)))-b[i]) for i in range(len(beta)))<1e-10
    return ym+sum(b*(test[k]-m)/s for b,k,m,s in zip(beta,keys,ms,ss))
def quantile(v,q):
    x=sorted(v);p=(len(x)-1)*q;lo=int(p);hi=min(lo+1,len(x)-1);return x[lo]+(p-lo)*(x[hi]-x[lo])
def analyze(rows):
    keys={"Mnull":[],"M1_initial":["initial"],"M2_autonomy":["autonomy"],"M3_both":["initial","autonomy"]}
    losses={k:[] for k in keys}
    for i,r in enumerate(rows):
        tr=rows[:i]+rows[i+1:]
        for k,v in keys.items():losses[k].append((r["y"]-ridge(tr,r,v))**2)
    base=mean(losses["Mnull"]);out={}
    for k in ("M1_initial","M2_autonomy","M3_both"):
        dif=[a-b for a,b in zip(losses["Mnull"],losses[k])]
        rng=random.Random(20261210)
        draws=[mean(rng.choices(dif,k=len(dif))) for _ in range(4000)]
        ci=[quantile(draws,.025),quantile(draws,.975)]
        out[k]={"MSE":mean(losses[k]),"relative_MSE_reduction":mean(dif)/base,"mean_gain":mean(dif),"positive_folds":sum(x>0 for x in dif),"sorted_fold_gains":sorted(dif),"fixed_fold_bootstrap_95":ci}
    a=out["M1_initial"]
    a["frozen_positive_gate"]=a["mean_gain"]>0 and a["positive_folds"]>=7 and a["fixed_fold_bootstrap_95"][0]>0
    return {"baseline_MSE":base,"models":out}
def descriptive(a):
    return {"mean_mm":mean(a),"SD_mm":sd(a),"CV":sd(a)/mean(a),"range_mm":[min(a),max(a)]}
def synthetic():
    assert timeavg({6:2,9:2,21:2},(6,9,21))==2
    assert timeavg({6:6,9:9,21:21},(6,9,21))==13.5
    tr=[{"initial":1.,"y":2.},{"initial":3.,"y":4.}]
    assert abs(ridge(tr,{"initial":2.},["initial"])-3)<1e-12
    assert abs(ridge(tr,{"initial":3.},["initial"])-(3+2/3))<1e-12
    print("CM02B_SYNTHETIC_PASS",flush=True)
def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true");p.add_argument("--output",type=Path)
    a=p.parse_args()
    if a.self_test:synthetic();return 0
    if not a.output:p.error("--output required")
    try:
        m=load();fs=[f for f in m["files"] if f["key"]=="Makowskietal2025dataset.xlsx"];assert len(fs)==1
        b=raw(fs[0]);assert len(b)==22769 and hashlib.sha256(b).hexdigest()==SHA
        w=openpyxl.load_workbook(io.BytesIO(b),read_only=True,data_only=True)
        it=iter(w["retraction dataset"].values);assert next(it)==("pop","actualtime","autonomy","mod.length.pixels")
        by={};n=0
        for pop,t,aut,L in it:
            assert isinstance(pop,str) and pop.strip() and t in ("0","6","9","21")
            t=int(t)
            assert isinstance(aut,(int,float)) and 0<=aut<=1 and isinstance(L,(int,float)) and math.isfinite(L) and L>=0
            q=by.setdefault(pop,{"autonomy":aut,"v":{}})
            assert abs(q["autonomy"]-aut)<1e-10 and t not in q["v"]
            q["v"][t]=L*.05/15.26;n+=1
        assert n==36 and len(by)==9 and all(set(q["v"])==set(TIMES) for q in by.values())
        rr=[{"initial":q["v"][0],"y":timeavg(q["v"],(6,9,21)),"autonomy":q["autonomy"],"full":timeavg(q["v"],TIMES)} for pop,q in sorted(by.items())]
        x=[r["initial"] for r in rr];y=[r["y"] for r in rr];aut=[r["autonomy"] for r in rr]
        res={"status":"CM02B_ORIGINAL_SOURCE_COMPLETE","source_sha256":SHA,"populations":9,"population_time_cells":36,
             "timepoint_stats_mm":{str(t):descriptive([q["v"][t] for q in by.values()]) for t in TIMES},
             "future_6_21h_timeweighted_mean":descriptive(y),"full_0_21h_timeweighted_mean":descriptive([r["full"] for r in rr]),
             "pearson_initial_vs_future":statistics.correlation(x,y),"pearson_autonomy_vs_future":statistics.correlation(aut,y),
             "pearson_autonomy_vs_initial":statistics.correlation(aut,x),
             "prediction":analyze(rr),"actual_pollen_export_paternity_or_Ne_measured":False,"source_rows_or_population_ids_exported":False}
    except Exception as e:res={"status":"CM02B_SOURCE_OR_SCHEMA_STOP","reason":type(e).__name__+": "+str(e)[:200]}
    a.output.write_text(json.dumps(res,sort_keys=True,indent=2)+"\n");print(json.dumps(res,sort_keys=True),flush=True)
    return 0 if res["status"]=="CM02B_ORIGINAL_SOURCE_COMPLETE" else 1
if __name__=="__main__":raise SystemExit(main())
