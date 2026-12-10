#!/usr/bin/env python3
"""CM03B: frozen population-heldout functional projection, original source."""
import argparse, collections, hashlib, io, json, math, random, statistics
from pathlib import Path
import openpyxl
from cm03a_pollen_source import load_source
SHA="b81b77248b75330049e1ddd8ae026db127f838e979620a0415a5addb9a7e8f27"
GROUPS=("B","M","H")
COLS=(
("Bumblebee Rate","Bumblebee Female Proportion","Bumble Male Proportion","Bumble Female Rate","Bumble Male Rate","Bubmlebee Grains Dep","Bubmlebee Grains Rem","Bumble Grains Dep Per Hour","Bumble Grains Rem Per Hour","Bumble Depletion"),
("Megachile Rate","Megachile Female Proportion","Megachile Male Proportion","Megachile Female Rate","Megachile Male Rate","Megachile Grains Dep","Megachile Grains Rem","Mega Grains Dep Per Hour","Mega Grains Rem Per Hour","Mega Depletion"),
("Small Rate","Small Bee Female Proportion","Small Male Proportion","Small Female Rate","Small Male Rate","Small Grains Dep","Small Grains Rem","Small Grains Dep Per Hour","Small Grains Rem Per Hour","Sml Depletion"))
def mean(x): return statistics.mean(x)
def finite(v):
    if isinstance(v,bool) or not isinstance(v,(float,int)) or not math.isfinite(v):raise ValueError("non-finite or nonnumeric required value")
    return float(v)
def read_rows(ws):
    it=iter(ws.values);h=next(it)
    if len(set(h))!=len(h):raise ValueError("duplicate header")
    return [dict(zip(h,r)) for r in it if any(v is not None for v in r)]
def close(a,b):
    return abs(a-b)<=max(1e-6,.005*max(abs(a),abs(b)))
def pop_data(w):
    rr=read_rows(w["PopVis Rates_ PL_Depletion"])
    if len(rr)!=23 or len({str(r["Population"]) for r in rr})!=23 or any(r["Population"] is None for r in rr):raise ValueError("population frame mismatch")
    out=[];errors=collections.Counter();consts=collections.defaultdict(list);maxerr=collections.defaultdict(float)
    def compare(label,a,b):
        maxerr[label]=max(maxerr[label],abs(a-b))
        if not close(a,b):errors[label]+=1
    for r in rr:
        pl=finite(r["Pollen Limitation 2016"])
        if pl<0:raise ValueError("negative source PL")
        z={"y":math.sqrt(pl),"raw_pl":pl};P=R=V=0.
        for g,cs in zip(GROUPS,COLS):
            v,fp,mp,fv,mv,dp,rm,ph,rh,dh=[finite(r[c]) for c in cs]
            if min(v,fp,mp,fv,mv,dp,rm,ph,rh)<0 or max(fp,mp)>1:raise ValueError("invalid rates or fractions")
            for k,val in zip(("fp","mp","dp","rm"),(fp,mp,dp,rm)):consts[g+k].append(val)
            if abs(fp+mp-1)>.005:errors[g+"_phase_sum"]+=1
            compare(g+"_female_rate",fv,v*fp);compare(g+"_male_rate",mv,v*mp)
            compare(g+"_deposit_hour",ph,v*fp*dp);compare(g+"_remove_hour",rh,v*mp*rm)
            compare(g+"_depletion",dh,rh-ph)
            z[g]=v;P+=ph;R+=rh;V+=v
        z.update(P=P,R=R,V=V,D=R-P);out.append(z)
    variations={k:max(v)-min(v) for k,v in consts.items()}
    for k,v in variations.items():
        if v>1e-8:errors[k+"_nonconstant"]+=1
    diag={"n":len(rr),"closure_failure_counts":dict(errors),"maximum_absolute_closure_error":dict(maxerr),"coefficient_range_widths":variations}
    if errors:return None,diag
    diag["fixed_coefficients"]={k:v[0] for k,v in consts.items()}
    return out,diag
def solve(a,b):
    n=len(b);m=[list(row)+[v] for row,v in zip(a,b)]
    for i in range(n):
        j=max(range(i,n),key=lambda k:abs(m[k][i]));m[i],m[j]=m[j],m[i]
        if abs(m[i][i])<1e-12:raise ValueError("singular")
        s=m[i][i];m[i]=[v/s for v in m[i]]
        for j in range(n):
            if i!=j:
                s=m[j][i];m[j]=[x-s*y for x,y in zip(m[j],m[i])]
    x=[r[-1] for r in m]
    assert max(abs(sum(v*y for v,y in zip(r,x))-q) for r,q in zip(a,b))<1e-8
    return x
def predict(tr,te,keys):
    y=[r["y"] for r in tr];ym=mean(y)
    if not keys:return ym
    cols=[[r[k] for r in tr] for k in keys];mu=[mean(v) for v in cols];sd=[statistics.pstdev(v) for v in cols]
    if min(sd)<=0:raise ValueError("constant training predictor")
    z=[[(v-m)/s for v in c] for c,m,s in zip(cols,mu,sd)]
    a=[[sum(x*y for x,y in zip(c,d))+(i==j) for j,d in enumerate(z)] for i,c in enumerate(z)]
    b=[sum(x*(v-ym) for x,v in zip(c,y)) for c in z]
    beta=solve(a,b)
    return ym+sum(b*(te[k]-m)/s for b,k,m,s in zip(beta,keys,mu,sd))
def quantile(x,q):
    x=sorted(x);v=(len(x)-1)*q;i=int(v);j=min(i+1,len(x)-1)
    return x[i]+(v-i)*(x[j]-x[i])
def compare_loss(a,b):
    d=[x-y for x,y in zip(a,b)];rng=random.Random(20261210)
    draws=[mean(rng.choices(d,k=len(d))) for _ in range(4000)]
    ci=[quantile(draws,.025),quantile(draws,.975)]
    return {"mean_gain":mean(d),"relative_gain":mean(d)/mean(a),"positive_folds":sum(x>0 for x in d),"fixed_fold_bootstrap_95":ci,"sorted_fold_gains":sorted(d)}
def models(rows):
    spec={"mean":[],"total_visits":["V"],"group_visits":["B","M","H"],"function_RP":["R","P"],"removal_only":["R"],"deposition_only":["P"],"net_depletion":["D"]}
    loss={k:[] for k in spec}
    for i,row in enumerate(rows):
        tr=rows[:i]+rows[i+1:]
        for k,s in spec.items():loss[k].append((row["y"]-predict(tr,row,s))**2)
    primary=compare_loss(loss["group_visits"],loss["function_RP"])
    primary["frozen_positive_gate"]=primary["mean_gain"]>0 and primary["positive_folds"]>=16 and primary["fixed_fold_bootstrap_95"][0]>0
    return {"primary_function_vs_group":primary,"MSE":{k:mean(v) for k,v in loss.items()},
            "secondary_vs_mean":{k:compare_loss(loss["mean"],v) for k,v in loss.items() if k!="mean"}}
def ranks(rows,k,l):
    c=d=t1=t2=tb=0
    for i,a in enumerate(rows):
        for b in rows[i+1:]:
            x=a[k]-b[k];y=a[l]-b[l]
            if x==0 and y==0:tb+=1
            elif x==0:t1+=1
            elif y==0:t2+=1
            elif x*y>0:c+=1
            else:d+=1
    den=math.sqrt((c+d+t1)*(c+d+t2))
    return {"pairs":c+d+t1+t2+tb,"concordant":c,"discordant":d,"tie_x":t1,"tie_y":t2,"tie_both":tb,
            "tau_b":(c-d)/den if den else None,"pearson":statistics.correlation([r[k] for r in rows],[r[l] for r in rows])}
def assay(w,ws,group,outcome,expected,closure=None):
    rows=read_rows(w[ws]);by=collections.defaultdict(list);bad=0
    try:
        if len(rows)!=expected:raise ValueError("row count mismatch")
        for r in rows:
            g=r[group]
            if g not in GROUPS:raise ValueError("unknown pollinator category")
            y=finite(r[outcome])
            if closure and not closure(r,y):bad+=1
            by[g].append(y)
        if bad:raise ValueError("assay closure mismatch")
        if set(by)!=set(GROUPS):raise ValueError("incomplete visitor categories")
        return {"status":"ASSAY_COMPLETE","n":len(rows),"groups":{g:{"n":len(v),"mean":mean(v),"SD":statistics.stdev(v),"median":statistics.median(v)} for g,v in sorted(by.items())}}
    except Exception as e:return {"status":"ASSAY_STOP","n":len(rows),"closure_failures":bad,"reason":str(e)}
def selftest():
    assert abs(predict([{"y":2.,"x":1.},{"y":4.,"x":3.}],{"x":3.},["x"])-(3+2/3))<1e-12
    a=ranks([{"x":1,"y":3},{"x":2,"y":2},{"x":3,"y":1}],"x","y")
    assert a["discordant"]==3 and a["tau_b"]==-1
    assert solve([[2,0],[0,3]],[2,6])==[1,2]
    print("CM03B_SYNTHETIC_PASS",flush=True)
def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true");p.add_argument("--output",type=Path);a=p.parse_args()
    if a.self_test:selftest();return 0
    if a.output is None:p.error("--output required")
    try:
        b,m=load_source();assert hashlib.sha256(b).hexdigest()==SHA
        w=openpyxl.load_workbook(io.BytesIO(b),read_only=True,data_only=True)
        rows,diag=pop_data(w)
        if rows is None:res={"status":"CM03B_POPULATION_CLOSURE_STOP","source_sha256":SHA,"diagnostic":diag,"prediction_computed":False}
        else:
            dep=assay(w,"Pollen Deposition Efficiency","Pollinator","ScaledPoll",93,lambda r,y:close(y,finite(r["TotalPoll"])-finite(r["MeanUnvisited"])))
            rem=assay(w,"Pollen Removal Efficiency","Poll","TotalRemoved",129,lambda r,y:close(finite(r["PollenCountedScaled"]),250*finite(r["PollenCounted"])) and close(y,max(0,finite(r["MeanUnvisitedScaled"])-finite(r["PollenCountedScaled"]))))
            seed=assay(w,"Seed Set Efficiency","Pollinator","Seeds",118)
            ratio=None
            if dep["status"]==rem["status"]=="ASSAY_COMPLETE":
                ratio={g:dep["groups"][g]["mean"]/rem["groups"][g]["mean"] for g in GROUPS}
            res={"status":"CM03B_ORIGINAL_SOURCE_COMPLETE","source_sha256":SHA,"diagnostic":diag,"prediction":models(rows),"rank_correspondence":{k+"_"+l:ranks(rows,k,l) for k,l in (("R","P"),("V","R"),("V","P"))},"assays":{"deposition":dep,"removal":rem,"seed_set":seed,"independent_group_mean_ratio_deposition_to_removal":ratio},"actual_paternity_or_Ne_measured":False,"raw_ids_exported":False}
    except Exception as e:res={"status":"CM03B_SOURCE_OR_SCHEMA_STOP","reason":type(e).__name__+": "+str(e)[:200],"prediction_computed":False}
    a.output.write_text(json.dumps(res,indent=2,sort_keys=True)+"\n")
    print(json.dumps(res,sort_keys=True),flush=True)
    return 0 if res["status"]=="CM03B_ORIGINAL_SOURCE_COMPLETE" else 1
if __name__=="__main__":raise SystemExit(main())
