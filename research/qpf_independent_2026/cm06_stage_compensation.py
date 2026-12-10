#!/usr/bin/env python3
"""CM06: fixed stage-resolved fitness-index decomposition, not realized population rescue."""
import argparse, collections, hashlib, io, json, math, random, statistics
from pathlib import Path
from unittest.mock import patch
import openpyxl
import cm05b_history_ecology as prior
from cm05a2_phenotype_source import load, norm

STAGES=("germination","survival","flowers","seeds")
N=24
BOOT=4000
SEED=20261211
def ck(x,msg):
    if not x: raise ValueError(msg)
def mean(xs): return statistics.mean(xs)
def quantile(xs,p):
    a=sorted(xs);i=(len(a)-1)*p;j=int(i);k=min(j+1,len(a)-1)
    return a[j]+(i-j)*(a[k]-a[j])
def desc(xs):
    return {"mean":mean(xs),"median":statistics.median(xs),"range":[min(xs),max(xs)],"SD":statistics.stdev(xs)}
def prod(xs): return math.prod(xs)
def geom(xs): return math.exp(mean([math.log(x) for x in xs]))
def boot_mean(xs,blocks=None):
    """If blocks are supplied, first average within block, then bootstrap blocks."""
    if blocks is not None:
        z=collections.defaultdict(list)
        for k,x in zip(blocks,xs):z[k].append(x)
        xs=[mean(v) for k,v in sorted(z.items())]
    rng=random.Random(SEED)
    b=[mean(rng.choices(xs,k=len(xs))) for _ in range(BOOT)]
    return {"estimate":mean(xs),"percentile_95":[quantile(b,.025),quantile(b,.975)],"units":len(xs)}
def ratios(a,b):
    r=[x/y for x,y in zip(a,b)]
    c=[prod(r[:i+1]) for i in range(len(r))]
    for i,v in enumerate(c):
        ck(math.isclose(v,math.exp(sum(math.log(x) for x in r[:i+1])),rel_tol=1e-12),"log closure failure")
    return r,c
def ratio_stats(xs,states):
    logs=[math.log(x) for x in xs]
    b=boot_mean(logs);bs=boot_mean(logs,states)
    return {**desc(xs),"geometric_mean":math.exp(b["estimate"]),
      "geometric_mean_percentile_95":[math.exp(x) for x in b["percentile_95"]],
      "equal_state_geometric_mean":math.exp(bs["estimate"]),
      "equal_state_geometric_mean_percentile_95":[math.exp(x) for x in bs["percentile_95"]],
      "mean_log_ratio":b["estimate"],"mean_log_percentile_95":b["percentile_95"],
      "n_above_one":sum(x>1 for x in xs),"n_below_one":sum(x<1 for x in xs),"n_equal_one":sum(x==1 for x in xs)}
def stage_summary(rows,key,stages):
    states=[r["state"] for r in rows]
    out={}
    for j,k in enumerate(stages):
        stage=[r[key+"_stage"][j] for r in rows]
        cumulative=[r[key+"_cum"][j] for r in rows]
        q=ratio_stats(cumulative,states)
        arithmetic=boot_mean(cumulative);state=boot_mean(cumulative,states)
        q.update(arithmetic_mean_percentile_95=arithmetic["percentile_95"],
                 equal_state_arithmetic_mean=state["estimate"],equal_state_arithmetic_mean_percentile_95=state["percentile_95"])
        out[k]={"stage":ratio_stats(stage,states),"cumulative":q}
    return out
def analyze():
    b,meta,f=load();ck(hashlib.sha256(b).hexdigest()==prior.SHA,"source SHA changed")
    with patch.object(prior,"load",return_value=(b,meta,f)):
        old,dist_error=prior.source_rows()
    rep=prior.reproduction(old)
    if rep["status"]!="REPRODUCTION_PASS":
        return {"status":"CM06_AUTHOR_REPRODUCTION_STOP","reproduction":rep,"new_effect_computed":False}
    by={r["pop"]:r for r in old}
    w=openpyxl.load_workbook(io.BytesIO(b),read_only=True,data_only=True)
    raw=prior.read_rows(w["data"])
    ck(len(raw)==N and len(by)==N,"24-population frame required")
    rows=[]
    for r in raw:
        p=norm(r["Population"]);ck(p in by,"unexpected population")
        v={}
        for treatment in ("S","W","B"):
            k=STAGES if treatment!="B" else STAGES[:3]
            a=[prior.num(r[treatment+"_"+s]) for s in k]
            ck(all(x>0 for x in a) and a[0]<=1 and a[1]<=1,"invalid or zero required stage")
            v[treatment]=a
        sr,sc=ratios(v["S"],v["W"])
        br,bc=ratios(v["B"],v["W"][:3])
        a=by[p]
        ck(math.isclose(1-sc[-1],a["inbreeding_depression"],abs_tol=1e-12),"I closure")
        ck(math.isclose(bc[-1]-1,a["drift_load"],abs_tol=1e-12),"L closure")
        rows.append({**a,"S_stage":sr,"S_cum":sc,"B_stage":br,"B_cum":bc})
    ck(len({x["pop"] for x in rows})==N,"population duplication")
    states=[r["state"] for r in rows]
    S=stage_summary(rows,"S",STAGES);B=stage_summary(rows,"B",STAGES[:3])
    ts=[[1/x for x in r["S_cum"]] for r in rows]
    extra=[t[-1]/t[0] for t in ts]
    ex=ratio_stats(extra,states)
    ex["frozen_support_gate"]=ex["mean_log_percentile_95"][0]>0 and ex["n_above_one"]>=18
    T={s:ratio_stats([t[i] for t in ts],states) for i,s in enumerate(STAGES)}
    for s,i in zip(STAGES,range(len(STAGES))):
        T[s]["count_above_1_2"]=sum(t[i]>1.2 for t in ts)
    T4=[t[-1] for t in ts]
    bmean=sum(B[s]["stage"]["mean_log_ratio"] for s in STAGES[:3])
    ck(math.isclose(bmean,B["flowers"]["cumulative"]["mean_log_ratio"],abs_tol=1e-12),"B log decomposition")
    smean=sum(S[s]["stage"]["mean_log_ratio"] for s in STAGES)
    ck(math.isclose(smean,S["seeds"]["cumulative"]["mean_log_ratio"],abs_tol=1e-12),"S log decomposition")
    def corr(x,k):return statistics.correlation(x,[r[k] for r in rows])
    return {"status":"CM06_ORIGINAL_SOURCE_COMPLETE","populations":N,"states":len(set(states)),"source_SHA256":prior.SHA,
      "author_reproduction_status":rep["status"],"reproduced_I_mean":rep["inbreeding_depression"]["mean"],
      "reproduced_L_mean":rep["load"]["mean"],"reproduced_original_R2":rep["original_24_OLS"]["R2"],
      "self_vs_within":S,"between_vs_within":B,
      "self_log_deficit_contributions":{s:(S[s]["stage"]["mean_log_ratio"]/smean if abs(smean)>1e-12 else None) for s in STAGES},
      "between_log_ratio_contributions":{s:(B[s]["stage"]["mean_log_ratio"]/bmean if abs(bmean)>1e-12 else None) for s in STAGES[:3]},
      "compensation_factors":T,"later_stage_extra_factor":ex,
      "early_no_cost_late_cost_count":sum(t[0]<=1<t[-1] for t in ts),
      "early_le_1_2_late_gt_1_2_count":sum(t[0]<=1.2<t[-1] for t in ts),
      "final_factor_gt_2_count":sum(x>2 for x in T4),
      "between_germination_to_cumulative_sign_reversal":sum((r["B_cum"][0]-1)*(r["B_cum"][-1]-1)<0 for r in rows),
      "between_germination_nonpositive_to_late_positive":sum(r["B_cum"][0]<=1<r["B_cum"][-1] for r in rows),
      "diagnostic_correlations":{"log_T4_autonomy":corr([math.log(x) for x in T4],"y"),
        "log_T4_distance":corr([math.log(x) for x in T4],"distance"),
        "log_T4_thetaW":corr([math.log(x) for x in T4],"thetaW"),
        "log_BW_flowers_distance":corr([math.log(r["B_stage"][2]) for r in rows],"distance"),
        "log_cumulative_BW_distance":corr([math.log(r["B_cum"][-1]) for r in rows],"distance")},
      "new_effect_computed":True,"actual_population_growth_or_seed_compensation_observed":False,
      "actual_Ne_or_selfing_estimated":False,"raw_rows_or_population_ids_exported":False}
def test():
    r,c=ratios([.8,.75,2,3],[.8,1,4,6])
    assert r==[1,.75,.5,.5] and c[-1]==.1875
    assert 1/c[-1]/(1/c[0])==1/(.75*.5*.5)
    x=ratio_stats([2.,2.,2.],["a","b","c"])
    assert abs(x["geometric_mean"]-2)<1e-12 and x["n_above_one"]==3
    assert boot_mean([1.,3.,4.],["a","a","b"])["estimate"]==3
    print("CM06_SYNTHETIC_PASS",flush=True)
def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true");p.add_argument("--output",type=Path);a=p.parse_args()
    if a.self_test:test();return 0
    if a.output is None:p.error("--output required")
    try:r=analyze()
    except Exception as e:r={"status":"CM06_SOURCE_OR_SCHEMA_STOP","reason":type(e).__name__+": "+str(e)[:200],"new_effect_computed":False}
    a.output.write_text(json.dumps(r,indent=2,sort_keys=True)+"\n")
    print(json.dumps(r,sort_keys=True),flush=True)
    return 0 if r["status"]=="CM06_ORIGINAL_SOURCE_COMPLETE" else 1
if __name__=="__main__":raise SystemExit(main())
