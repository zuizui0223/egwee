#!/usr/bin/env python3
"""CM05B locked, source-matched historical/current autonomy comparison."""
import argparse, collections, hashlib, io, json, math, re, statistics
from pathlib import Path
import openpyxl
from cm05a2_phenotype_source import load, norm
from cm03a_pollen_source import load_source as pollen_source
from cm03b_pollen_transfer import predict, compare_loss, solve
SHA="b9ade95917ae9f17380bbb23152c13a5f053e002e0046eb51514565912f5e806"
POLL_SHA="b81b77248b75330049e1ddd8ae026db127f838e979620a0415a5addb9a7e8f27"
# Exact population rows, Evolution Letters 2019 Table 1, independently checked
# against the official article HTML and CM05A Europe PMC JATS XML receipt.
TABLE1="""KY51,121,68877,9.697,9.493,-0.032
OH119,322,70619,9.968,10.585,0.136
IN77,331,69169,6.992,8.020,0.249
IN46,347,71996,8.174,8.668,0.078
ALBG,378,68256,7.855,8.984,0.223
TN19,432,67433,6.990,8.062,0.263
OH64,487,68633,7.628,8.447,0.174
PA27,534,66719,5.622,6.696,0.285
AL2012,574,66657,6.822,7.903,0.198
MI127,606,70537,6.563,7.738,0.281
MI126,611,68317,5.730,6.982,0.251
AL79,625,64240,7.991,8.776,0.167
MO49,687,70488,8.818,9.570,0.157
MO116,691,71798,7.344,7.941,0.132
AR56,709,69202,7.186,7.899,0.146
MO57,775,66835,7.337,7.816,0.143
MO115,775,71041,7.712,8.259,0.117
AR125,831,68335,6.837,7.938,0.282
WI128,880,66230,4.191,5.293,0.283
IA10,1037,66563,6.346,7.534,0.297
OK61,1058,67494,4.830,5.936,0.308
KS60,1075,69821,7.020,8.095,0.221
MN117,1195,69150,6.801,7.587,0.192
MN118,1366,70914,6.210,7.342,0.250"""
H=["distance","drift_load","inbreeding_depression"]
E=["V","B_fraction"]
G=["lat","lon"]
def ck(x,msg):
    if not x:raise ValueError(msg)
def num(x):
    ck(not isinstance(x,bool) and isinstance(x,(int,float)) and math.isfinite(x),"nonnumeric/nonfinite required source cell")
    return float(x)
def mean(x):return statistics.mean(x)
def corr(rows,a,b):return statistics.correlation([r[a] for r in rows],[r[b] for r in rows])
def stats(x):return {"mean":mean(x),"SD":statistics.stdev(x),"range":[min(x),max(x)]}
def read_rows(ws):
    it=iter(ws.values);h=next(it)
    cols=[x for x in h if x is not None]
    ck(len(cols)==len(set(cols)),"duplicate nonempty header")
    return [{k:v for k,v in zip(h,row) if k is not None} for row in it if any(x is not None for x in row)]
def ols(rows,keys):
    y=[r["y"] for r in rows];ym=mean(y);ysd=statistics.pstdev(y)
    ck(ysd>0,"constant outcome")
    if not keys:return {"R2":0.,"standardized_coefficients":{}}
    cols=[[r[k] for r in rows] for k in keys]
    mu=[mean(v) for v in cols];sd=[statistics.pstdev(v) for v in cols]
    ck(min(sd)>0,"constant OLS predictor")
    z=[[(x-m)/s for x in v] for v,m,s in zip(cols,mu,sd)]
    a=[[sum(x*y for x,y in zip(u,v)) for v in z] for u in z]
    b=[sum(x*(v-ym) for x,v in zip(u,y)) for u in z]
    beta=solve(a,b)
    pred=[ym+sum(c*zj[i] for c,zj in zip(beta,z)) for i in range(len(rows))]
    sse=sum((v-p)**2 for v,p in zip(y,pred));sst=sum((v-ym)**2 for v in y)
    return {"R2":1-sse/sst,"standardized_coefficients":{k:v/ysd for k,v in zip(keys,beta)}}
def reproduction(rows):
    sL=stats([r["drift_load"] for r in rows]);sI=stats([r["inbreeding_depression"] for r in rows])
    c={"distance_autonomy":corr(rows,"distance","y"),"load_autonomy":corr(rows,"drift_load","y"),
       "ID_autonomy":corr(rows,"inbreeding_depression","y"),"distance_load":corr(rows,"distance","drift_load"),
       "load_ID":corr(rows,"drift_load","inbreeding_depression"),"load_thetaW":corr(rows,"drift_load","thetaW"),
       "load_TajimaD":corr(rows,"drift_load","TajimaD"),"distance_thetaW":corr(rows,"distance","thetaW")}
    m=ols(rows,H)
    d={"load_mean":sL["mean"],"load_min":sL["range"][0],"load_max":sL["range"][1],
       "ID_mean":sI["mean"],"ID_min":sI["range"][0],"ID_max":sI["range"][1],**c,"R2":m["R2"]}
    target={"load_mean":.11,"load_min":-.22,"load_max":.53,"ID_mean":.44,"ID_min":.18,"ID_max":.70,
            "distance_autonomy":.63,"load_autonomy":.54,"ID_autonomy":-.07,"distance_load":.465,"load_ID":-.54,
            "load_thetaW":-.458,"load_TajimaD":.538,"distance_thetaW":-.557,"R2":.52}
    failed={k:{"observed":v,"published":target[k],"abs_difference":abs(v-target[k])} for k,v in d.items()
            if abs(v-target[k])>(.02 if k in ("load_thetaW","load_TajimaD","distance_thetaW","R2") else .015)}
    if any(m["standardized_coefficients"][k]<=0 for k in H):failed["coefficient_sign"]="does not reproduce published positive estimates"
    return {"status":"REPRODUCTION_PASS" if not failed else "REPRODUCTION_STOP","load":sL,"inbreeding_depression":sI,"correlations":c,"original_24_OLS":m,"failed_checks":failed}
def source_rows():
    b,m,f=load();ck(hashlib.sha256(b).hexdigest()==SHA,"phenotypic SHA mismatch")
    w=openpyxl.load_workbook(io.BytesIO(b),read_only=True,data_only=True)
    raw=read_rows(w["data"])
    ck(len(raw)==24,"phenotype population row count")
    table={}
    for l in TABLE1.splitlines():
        p,d,bp,tw,tp,td=l.split(",")
        table[norm(p)]=(float(d),int(bp),float(tw),float(tp),float(td))
    ck(len(table)==24,"Table 1 duplicate keys")
    rows=[];dd=[]
    for r in raw:
        p=norm(r["Population"]);ck(p in table,"Table 1 unmatched population")
        d=num(r["Origin_Distance "]);A=num(r["Autonomy"])
        ck(d>0 and 0<=A<=1,"invalid distance/autonomy")
        d1,bp,tw,tp,td=table[p];dd.append(abs(d-d1));ck(abs(d-d1)<=2,"Table 1 distance disagreement")
        def fitness(c,seed=False):
            g=num(r[c+"_germination"]);s=num(r[c+"_survival"]);f=num(r[c+"_flowers"])
            ck(0<=g<=1 and 0<=s<=1 and f>=0,"invalid cross-type life stage")
            x=g*s*f
            if seed:
                v=num(r[c+"_seeds"]);ck(v>=0,"negative seed count");x*=v
            ck(x>0,"zero cumulative fitness")
            return x
        B=fitness("B");W=fitness("W");Ws=fitness("W",True);S=fitness("S",True)
        ck(Ws>S,"published cumulative inbreeding depression domain not met")
        rows.append({"pop":p,"state":p[:2],"distance":d,"y":A,"drift_load":(B-W)/W,
                     "inbreeding_depression":(Ws-S)/Ws,"thetaW":tw,"thetaPi":tp,"TajimaD":td,
                     "lat":num(r["Latitude"]),"lon":num(r["Longitude"])})
    ck(len({r["pop"] for r in rows})==24 and set(r["pop"] for r in rows)==set(table),"historical key bijection")
    return rows,max(dd)
def ecology_join(rows):
    b,_=pollen_source();ck(hashlib.sha256(b).hexdigest()==POLL_SHA,"CM03 SHA mismatch")
    w=openpyxl.load_workbook(io.BytesIO(b),read_only=True,data_only=True)
    pp=read_rows(w["PopVis Rates_ PL_Depletion"])
    ck(len(pp)==23,"pollination frame")
    by={}
    for r in pp:
        p=norm(r["Population"]);ck(p not in by,"duplicate normalized pollination key")
        v=[num(r[k]) for k in ("Bumblebee Rate","Megachile Rate","Small Rate")]
        ck(min(v)>=0 and sum(v)>0,"invalid visit rate")
        by[p]=(sum(v),v[0]/sum(v),num(r["Latitude"]),num(r["Longitude"]))
    old={r["pop"]:r for r in rows}
    ck(set(by)<=set(old) and len(set(old)-set(by))==1,"unexpected join")
    out=[];coords=[]
    for p in sorted(by):
        v,f,lat,lon=by[p];r=old[p]
        coords.append(max(abs(r["lat"]-lat),abs(r["lon"]-lon)))
        out.append({**r,"V":v,"B_fraction":f})
    return out,{"matched":len(out),"source_only":1,"pollen_only":0,
                "max_abs_coordinate_difference_degrees":max(coords)}
def cv(rows,block):
    spec={"mean":[],"H":H,"E":E,"HE":H+E}
    loss={k:[] for k in spec};state_loss={k:collections.defaultdict(list) for k in spec}
    for i,r in enumerate(rows):
        tr=[x for j,x in enumerate(rows) if (x["state"]!=r["state"] if block else j!=i)]
        for k,keys in spec.items():
            l=(r["y"]-predict(tr,r,keys))**2
            loss[k].append(l);state_loss[k][r["state"]].append(l)
    pr=compare_loss(loss["H"],loss["HE"])
    out={"MSE":{k:mean(v) for k,v in loss.items()},"primary_HE_vs_H":pr,
         "H_vs_E":compare_loss(loss["E"],loss["H"]),"H_vs_mean":compare_loss(loss["mean"],loss["H"])}
    if block:
        sl={k:{s:mean(v) for s,v in d.items()} for k,d in state_loss.items()}
        states=sorted(sl["H"])
        out.update(block_count=len(states),equal_state_MSE={k:mean(list(d.values())) for k,d in sl.items()},
                   equal_state_primary_gain=mean([sl["H"][s]-sl["HE"][s] for s in states]),
                   equal_state_positive_blocks=sum(sl["H"][s]>sl["HE"][s] for s in states))
    else:pr["frozen_positive_gate"]=pr["mean_gain"]>0 and pr["positive_folds"]>=16 and pr["fixed_fold_bootstrap_95"][0]>0
    return out
def partition(rows):
    h=ols(rows,H);e=ols(rows,E);he=ols(rows,H+E)
    out={"H":h,"E":e,"HE":he,"unique_H":he["R2"]-e["R2"],
         "unique_E":he["R2"]-h["R2"],"shared":h["R2"]+e["R2"]-he["R2"]}
    try:
        g=ols(rows,G);gh=ols(rows,G+H);ge=ols(rows,G+E);ghe=ols(rows,G+H+E)
        out["geography_sensitivity"]={"status":"COMPLETE","G":g,"GH":gh,"GE":ge,"GHE":ghe,
              "unique_H_beyond_GE":ghe["R2"]-ge["R2"],"unique_E_beyond_GH":ghe["R2"]-gh["R2"],
              "shared_beyond_G":gh["R2"]+ge["R2"]-g["R2"]-ghe["R2"]}
    except Exception as e:out["geography_sensitivity"]={"status":"STOP","reason":str(e)}
    return out
def synthetic():
    rr=[{"y":2+3*x,"a":float(x)} for x in range(5)]
    assert abs(ols(rr,["a"])["R2"]-1)<1e-12
    assert abs(ols(rr,["a"])["standardized_coefficients"]["a"]-1)<1e-12
    print("CM05B_SYNTHETIC_PASS",flush=True)
def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true");p.add_argument("--output",type=Path);a=p.parse_args()
    if a.self_test:synthetic();return 0
    if a.output is None:p.error("--output required")
    try:
        rr,dd=source_rows();rep=reproduction(rr)
        if rep["status"]!="REPRODUCTION_PASS":out={"status":"CM05B_REPRODUCTION_STOP","reproduction":rep,"new_comparison_computed":False}
        else:
            rows,join=ecology_join(rr)
            out={"status":"CM05B_ORIGINAL_SOURCE_COMPLETE","original_n":24,"common_n":23,
                "source_SHA256":SHA,"pollen_SHA256":POLL_SHA,"max_table1_distance_error_km":dd,"join":join,
                "reproduction":rep,"common_autonomy":stats([r["y"] for r in rows]),
                "common_correlations":{k:corr(rows,k,"y") for k in H+E+["thetaW","TajimaD"]},
                "population_holdout":cv(rows,False),"state_holdout_sensitivity":cv(rows,True),
                "variance_partition":partition(rows),"new_comparison_computed":True,
                "actual_Ne_selfing_or_temporal_causation_estimated":False,"raw_rows_exported":False}
    except Exception as e:out={"status":"CM05B_SOURCE_OR_SCHEMA_STOP","reason":type(e).__name__+": "+str(e)[:220],"new_comparison_computed":False}
    a.output.write_text(json.dumps(out,indent=2,sort_keys=True)+"\n");print(json.dumps(out,sort_keys=True),flush=True)
    return 0 if out["status"]=="CM05B_ORIGINAL_SOURCE_COMPLETE" else 1
if __name__=="__main__":raise SystemExit(main())
