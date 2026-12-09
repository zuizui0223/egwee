#!/usr/bin/env python3
"""HELI01A: source-only amended conditional recruitment-coverage test.
The original HELI01 stopped before fitting because one plot has 51 distinct
subplot labels across all years, contradicting the 50-cell metadata. No
verified crosswalk was located; exclude that whole plot, not its particular
records, and retain all remaining plots (including plots with empty cells).
This is a source-quality exclusion made before outcome fitting. Identical
predictors, thresholds, ridge, horizons and outcome definition. The original
stop is retained. The author archive is not asserted identical to Dryad.
Locked before reading numerical associations, 2026-12-06. ECH02 A-J and
RICH02 remain frozen. Bruna et al. Ecology 2023 DOI 10.1002/ecy.4174,
Dryad DOI 10.5061/dryad.stqjq2c8d. Official author GitHub archive pinned by
blob SHA. The archive has post-publication tag corrections (NEWS 2024);
not claimed byte-identical to Dryad. Independent of Echinacea, not of prior
HDP publications. Uriarte et al. 2010 (10.1890/09-0785.1), Cortes et al.
2013 (10.1111/mec.12495), Bruna et al. 2004 (10.1590/S0044-59672004000300012)
already studied spatial recruitment, gene dispersal and floral density.
Question here: incremental whole-plot transfer of conditional spatial
coverage of new seedlings, not a new local dispersal kernel or mate-limitation
measurement. Source uses 50 contiguous 10x10m subplots per 50x100m plot.
Source Rmd (52fc61305e5a36a2fa5a9c24936b4642b92dc5f2, blob
b33559207e36fb1b9b2b0c5920012b9bdb8fe96a) classifies reproduction by
nonmissing infl among post-seedling plants; positive recorded infl used here.
No missing flowering interpreted as verified zero biological flowering.
Outcome: U_new(t+1)/E_uniform[U|K_new(t+1)], K>=2, conditional on observed
recruit total (NOT a forecast of abundance). Restrict t>=2001, consecutive
observed t and t+1, prior t-1 observed, at least 2 recorded flowering
plants at t. Exclude nonconsecutive and initial/nonstandard 1998-2000
censuses, never fill unobserved years or assume missing plants dead.
Baseline M0: log1p post-seedling measured abundance, log1p flowering count,
log1p recorded inflorescence total, post-seedling coverage ratio, current
new-seedling log1p count and coverage ratio (0 when count zero, accompanied
by count), log1p next-year new count, linear year, habitat/ranch indicators.
M1 adds recorded-flowering coverage ratio. Uniform expected coverage is
50*(1-(49/50)^K), used as count normalization, not independent allocation
hypothesis. All continuous columns standardized training-only, fixed
ridge=1 with unpenalized intercept, equal plot-year weighting, held-out
entire plot. Both predictions clipped to feasible coverage-ratio interval.
Primary support: >=60 transitions, >=10 plots, >=3 held-out transitions
per represented plot, >=50 train rows and >=9 train plots per fold.
Pass requires positive pooled gain, >=70% plots with positive fold gain,
and >=70% folds with positive coefficient for floral coverage. Report
every fold, pooled/equal-plot gains, fixed-residual plot bootstrap (1999
draws, PCG64 20261206), no p-value for dependent folds. No changing
thresholds or model based on outcome. Source/design stops are not nulls.
All outputs aggregate; no individual IDs, site coordinates, or raw rows.
"""
import csv,io,json,hashlib,math,re
from collections import defaultdict,Counter
from pathlib import Path
from urllib.request import urlopen,Request
from urllib.error import HTTPError
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
BASE="https://raw.githubusercontent.com/BrunaLab/HeliconiaSurveys/master/data/survey_archive/"
FILES={"HDP_survey.csv":"f82a6f241493a979a2923d1c5deef6a1be0ff3ed","HDP_plots.csv":"6fc835fb870d8c43ae4a4fcf04d515f419e6db22"}
EPS=1e-10
class Stop(Exception):pass
def require(b,msg):
    if not b:raise Stop(msg)
def read(name):
    with urlopen(Request(BASE+name,headers={"User-Agent":"HDP conditional coverage research"}),timeout=30) as f:
        raw=f.read(16*1024*1024+1)
    require(len(raw)<16*1024*1024,"SOURCE_SIZE_CAP")
    sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
    require(sha==FILES[name],"SOURCE_BLOB_CHANGED_"+name)
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))),{"git_blob_sha":sha,"sha256":hashlib.sha256(raw).hexdigest(),"bytes":len(raw)}
def boolean(x):
    s=str(x).strip().lower()
    if s in ("true","t","1"):return True
    if s in ("false","f","0"):return False
    return None
def num(x):
    s=str(x).strip()
    if s.lower() in ("","na","nan","none","null"):return None
    try:v=float(s)
    except ValueError:raise Stop("NONNUMERIC_SOURCE_VALUE")
    require(math.isfinite(v),"NONFINITE_SOURCE_VALUE")
    return v
def eu(n):
    return -50*math.expm1(n*math.log(49/50)) if n>0 else 0.
def coverage(n,u):
    require(0<=u<=min(n,50),"INVALID_OCCUPANCY")
    return u/eu(n) if n else 0.
def prepare(data,plots,out):
    h={r["plot_id"]:(r["habitat"],r["ranch"]) for r in plots}
    require(len(h)==len(plots)==13,"PLOT_DENOMINATOR_CHANGED")
    require(set(x[0] for x in h.values())=={"forest","one","ten"},"HABITAT_SCHEMA_CHANGED")
    require(len({x[1] for x in h.values()})==3,"RANCH_SCHEMA_CHANGED")
    fields={"plot_id","subplot","plant_id","year","infl","recorded_sdlg","adult_no_tag","census_status"}
    require(bool(data) and fields<=set(data[0]),"SOURCE_HEADER_CHANGED")
    unique=set();per_id=defaultdict(set);per_plot=defaultdict(set);all_years=defaultdict(set)
    histories=defaultdict(list);states=Counter();flow_unknown=0;new_flags=0
    for r in data:
        p=r["plot_id"];s=r["subplot"];id=r["plant_id"];y=int(r["year"]);st=r["census_status"].strip().lower()
        require(p in h and id and re.fullmatch("[A-Za-z]+[0-9]+",s) is not None,"INVALID_PLOT_SUBPLOT_KEY")
        require((id,y) not in unique,"DUPLICATE_PLANT_YEAR")
        unique.add((id,y));per_id[id].add((p,s));per_plot[p].add(s);all_years[p].add(y);states[st]+=1
        isnew=boolean(r["recorded_sdlg"]);infl=num(r["infl"])
        require(infl is None or (infl>=0 and infl==int(infl)),"INVALID_INFLORESCENCE_COUNT")
        if st=="measured":
            require(isnew is not None,"MEASURED_SEEDLING_FLAG_MISSING")
            if isnew:
                new_flags+=1
                require(not (infl is not None and infl>0),"NEW_SEEDLING_WITH_FLOWERS")
        histories[(p,y)].append((s,id,st,isnew,infl))
    out["source_profile"]={"rows":len(data),"plants":len(per_id),"plots":len(h),"years":sorted({y for s in all_years.values() for y in s}),
       "census_status_counts":dict(states),"measured_seedling_flags":new_flags,"plot_years":len(histories),
       "subplot_count_histogram":dict(Counter(len(v) for v in per_plot.values())),
       "plant_ids_with_multiple_plot_subplots":sum(len(v)>1 for v in per_id.values())}
    require(len(per_id)==8586,"PUBLISHED_PLANT_COUNT_CHANGED")
    require(all(len(v)==1 for v in per_id.values()),"PLANT_LOCATION_INCONSISTENT")
    bad_grid={p for p,v in per_plot.items() if len(v)>50}
    require(len(bad_grid)==1 and all(len(per_plot[p])==51 for p in bad_grid),"GRID_AMENDMENT_SCOPE_CHANGED")
    require(all(1<=len(v) for v in per_plot.values()),"EMPTY_GRID")
    out["source_only_grid_exclusion"]={"plots":len(bad_grid),"rows":sum(len(v) for (p,y),v in histories.items() if p in bad_grid),"plant_count":sum(any(p in bad_grid for p,s in v) for v in per_id.values()),"plot_years":sum(p in bad_grid for p,y in histories),"no_subplots_remapped":True,"outcomes_seen_before_amendment":False}
    require(set(states)<={"measured","dead","missing","measured dead"},"STATUS_SCHEMA_CHANGED")
    # No earlier measured individual may be counted as a new recruit.
    first={}
    for (p,y),rs in histories.items():
        for s,i,st,flag,inf in rs:
            if st=="measured":first[i]=min(y,first.get(i,y))
    require(all(y==first[i] for (p,y),rs in histories.items() for s,i,st,flag,inf in rs if st=="measured" and flag),"SEEDLING_FLAG_NOT_FIRST_MEASURED")
    ag={}
    for (p,y),rs in histories.items():
        a=[r for r in rs if r[2]=="measured" and r[3] is False]
        f=[r for r in a if r[4] is not None and r[4]>0]
        n=[r for r in rs if r[2]=="measured" and r[3] is True]
        ag[p,y]={"adult_n":len(a),"adult_u":len({r[0] for r in a}),"flower_n":len(f),
                 "flower_u":len({r[0] for r in f}),"inflorescences":sum(r[4] for r in f),
                 "new_n":len(n),"new_u":len({r[0] for r in n})}
    records=[];excl=Counter()
    for (p,y),a in sorted(ag.items()):
        if p in bad_grid:excl["source_grid_exclusion"]+=1;continue
        if y<2001:excl["early_or_nonstandard"]+=1;continue
        if (p,y-1) not in ag or (p,y+1) not in ag:excl["nonconsecutive_or_last"]+=1;continue
        b=ag[p,y+1]
        if a["flower_n"]<2:excl["fewer_than_two_recorded_flowerers"]+=1;continue
        if b["new_n"]<2:excl["fewer_than_two_next_recruits"]+=1;continue
        hc,rc=h[p]
        x=[math.log1p(a["adult_n"]),math.log1p(a["flower_n"]),math.log1p(a["inflorescences"]),
           coverage(a["adult_n"],a["adult_u"]),math.log1p(a["new_n"]),coverage(a["new_n"],a["new_u"]),
           math.log1p(b["new_n"]),y]
        # Fixed categories (reference forest; alphabetical first ranch)
        x += [float(hc==v) for v in ("one","ten")]
        x += [float(rc==v) for v in sorted({v[1] for v in h.values()})[1:]]
        x += [coverage(a["flower_n"],a["flower_u"])]
        records.append({"p":p,"year":y,"x":x,"y":coverage(b["new_n"],b["new_u"]),
             "k":b["new_n"],"u":b["new_u"],"flower_n":a["flower_n"],"flower_u":a["flower_u"],"habitat":hc})
    out["support"]={"eligible_transitions":len(records),"represented_plots":len({r["p"] for r in records}),
       "by_habitat":dict(Counter(r["habitat"] for r in records)),"exclusions":dict(excl),
       "next_recruit_count_sum":sum(r["k"] for r in records)}
    return records
def fit(X,y,tr,te,k):
    a=X[tr];z=X[te];mu=a.mean(axis=0);sd=a.std(axis=0)
    aa=np.divide(a-mu,sd,out=np.zeros_like(a),where=sd>EPS);zz=np.divide(z-mu,sd,out=np.zeros_like(z),where=sd>EPS)
    aa=np.column_stack([np.ones(len(aa)),aa]);zz=np.column_stack([np.ones(len(zz)),zz])
    pen=np.eye(aa.shape[1]);pen[0,0]=0.
    coef=np.linalg.solve(aa.T@aa+pen,aa.T@y[tr])
    pred=zz@coef
    low=np.array([1/eu(i) for i in k[te]]);high=np.array([min(50,i)/eu(i) for i in k[te]])
    return np.clip(pred,low,high),float(coef[-1])
def run(out):
    data,ds=read("HDP_survey.csv");plots,ps=read("HDP_plots.csv")
    out["sources"]={"HDP_survey.csv":ds,"HDP_plots.csv":ps}
    rs=prepare(data,plots,out)
    p=np.array([r["p"] for r in rs]);sites=sorted(set(p))
    require(len(rs)>=60 and len(sites)>=10 and min(sum(p==s) for s in sites)>=3,"FIXED_SUPPORT_STOP")
    X=np.asarray([r["x"] for r in rs]);y=np.asarray([r["y"] for r in rs]);k=np.array([r["k"] for r in rs])
    require(np.std(X[:,-1])>EPS,"NO_ARRANGEMENT_VARIATION")
    e0=np.zeros(len(rs));e1=np.zeros(len(rs));fold=[]
    for i,s in enumerate(sites):
        tr=np.flatnonzero(p!=s);te=np.flatnonzero(p==s)
        require(len(tr)>=50 and len(set(p[tr]))>=9,"FIXED_TRAIN_SUPPORT_STOP")
        z0,_=fit(X[:,:-1],y,tr,te,k);z1,b=fit(X,y,tr,te,k)
        e0[te]=(z0-y[te])**2;e1[te]=(z1-y[te])**2
        fold.append({"fold":i,"n":len(te),"habitat":rs[int(te[0])]["habitat"],
                     "M0":float(e0[te].mean()),"M1":float(e1[te].mean()),"gain":float((e0[te]-e1[te]).mean()),
                     "standardized_coverage_coefficient":b})
    M0=float(e0.mean());M1=float(e1.mean());require(M0>EPS,"ZERO_BASELINE_MSE")
    wins=sum(r["gain"]>EPS for r in fold);pos=sum(r["standardized_coverage_coefficient"]>EPS for r in fold)
    sums=np.array([sum((e0-e1)[p==s]) for s in sites]);ns=np.array([sum(p==s) for s in sites])
    rng=np.random.default_rng(20261206);idx=rng.integers(len(sites),size=(1999,len(sites)))
    bs=sums[idx].sum(axis=1)/ns[idx].sum(axis=1)
    gain=M0-M1
    out.update(status="HELI01_EXECUTED",model_fitted=True,M0_MSE=M0,M1_MSE=M1,
               gain=gain,relative_error_reduction=gain/M0,positive_plot_folds=wins,positive_coefficient_folds=pos,
               plot_folds=len(sites),equal_plot_gain=float(np.mean([r["gain"] for r in fold])),
               fixed_residual_plot_bootstrap_95pct=np.quantile(bs,[.025,.975]).tolist(),
               coverage_coefficient_range=[min(r["standardized_coverage_coefficient"] for r in fold),max(r["standardized_coverage_coefficient"] for r in fold)],
               decision="SUPPORTED_CONDITIONAL_COVERAGE_INCREMENT" if gain>EPS and wins/len(sites)>=.7 and pos/len(sites)>=.7 else "NO_SUPPORTED_CONDITIONAL_COVERAGE_INCREMENT",
               folds=fold)
    return out
if __name__=="__main__":
    out={"status":"PENDING","model_fitted":False,"raw_records_exported":False,"conditional_on_next_recruit_count":True,
         "independent_of_echinacea":True,"mating_compatibility_measured":False,
         "source_publication":"10.1002/ecy.4174","data_publication":"10.5061/dryad.stqjq2c8d"}
    try:run(out)
    except Stop as e:out.update(status="HELI01_STOP",reason=str(e))
    except Exception as e:out.update(status="HELI01_TECHNICAL_STOP",reason=type(e).__name__)
    p=ROOT/"source_receipt/heli01a.json";p.parent.mkdir(exist_ok=True)
    p.write_text(json.dumps(out,indent=2)+"\n");print(json.dumps(out,indent=2))
