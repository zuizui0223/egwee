#!/usr/bin/env python3
"""ECH02A: locked, source-bound early/late offspring stage comparison."""
import json,math,random,statistics,subprocess,re
from collections import Counter,defaultdict
from pathlib import Path
from audit_echinacea_author_semantics import official_drum,pinned,rows
from audit_echinacea_longterm_sources import HANDLES
from audit_ech02_focal_circle_join import HASHES,c,integer,missing
from run_camp01_fixed_site_holdout import solve
ROOT=Path(__file__).resolve().parents[2]
LOCK="1447eeb1c86bd29ee625f6b7740b6a4cfd14a074"
SITE_AMENDMENT="d7d1e16e1c7d25a901fc59c8211c92283b45cc1c"
class Stop(Exception):pass
def number(v,field):
    if missing(v):return None
    try:x=float(c(v))
    except ValueError:raise Stop("NONNUMERIC_"+field)
    if not math.isfinite(x) or x<0:raise Stop("INVALID_"+field)
    return x
def canonical_sites(m,code,receipt):
    # Parse, never execute, the three exact source R site-name substitutions.
    from audit_ech02_site_label_components import components
    pat=r"""(?m)^\s*sling\.merged\$site\s*\[\s*sling\.merged\$site\s*%in%\s*(["'])([^"']+)\1\s*\]\s*(?:=|<-)\s*(["'])([^"']+)\3\s*(?:\#.*)?$"""
    substitutions=[(a,b) for _,a,__,b in re.findall(pat,code)]
    if len(substitutions)!=3:raise Stop("AUTHOR_SITE_SUBSTITUTIONS_NOT_EXACTLY_THREE")
    graph,info=components(m)
    author={}
    for r in m:
        prefix=c(r["focalCd"]).split("-")[0]
        label=prefix
        for old,new in substitutions:
            if label==old:label=new
        author[prefix]=label
    a2g=defaultdict(set);g2a=defaultdict(set)
    for prefix,label in author.items():
        a2g[label].add(graph[prefix]);g2a[graph[prefix]].add(label)
    receipt.update(author_site_substitutions=len(substitutions),author_recoded_site_count=len(set(author.values())),
        source_label_graph_components=info["connected_components"],
        author_sites_spanning_graph_components=sum(len(v)>1 for v in a2g.values()),
        graph_components_spanning_author_sites=sum(len(v)>1 for v in g2a.values()))
    if len(a2g)!=14 or len(g2a)!=14 or any(len(v)!=1 for v in a2g.values()) or any(len(v)!=1 for v in g2a.values()):
        raise Stop("AUTHOR_RECODE_GRAPH_DISAGREEMENT")
    return author

def prepare(m,s,code,doc,receipt):
    if len(m)!=1278 or len(s)!=11321:raise Stop("ORIGINAL_COUNT_CHANGED")
    if not re.search(r"sling\.merged\$site\s*<-.*strsplit\(sling\.merged\$focalCd\s*,\s*split\s*=\s*['\"]-['\"]",code):
        raise Stop("AUTHOR_CANONICAL_SITE_RULE_NOT_FOUND")
    if "by = 'focalCd'" not in code or "year prior to the seedling search year" not in doc:
        raise Stop("AUTHOR_JOIN_SEMANTICS_NOT_FOUND")
    site_codes=canonical_sites(m,code,receipt)
    mp={c(r["focalCd"]):r for r in m}
    if len(mp)!=1278 or any(missing(k) for k in mp):raise Stop("MATING_KEY_INVALID")
    allseed=defaultdict(dict);id_keys={};orphan=set();orphrows=0
    for r in s:
        k=c(r["focalCd"]);sid=c(r["slingCd"])
        if k not in mp:orphan.add(k);orphrows+=1;continue
        cy=integer(r["slingYr"]);yr=integer(r["year"]);my=integer(mp[k]["year"])
        if missing(sid) or cy is None or yr is None or my is None or cy!=my+1 or yr<cy:
            raise Stop("LINKED_SEEDLING_KEY_OR_YEAR_INVALID")
        if sid in id_keys and id_keys[sid]!=k:raise Stop("SEEDLING_MULTIPLE_CIRCLES")
        id_keys[sid]=k
        ages=allseed[k].setdefault(sid,{})
        a=yr-cy
        if a in ages:raise Stop("DUPLICATE_SEEDLING_AGE")
        ages[a]=integer(r["newLD"])
    if len(orphan)!=3 or len(id_keys)!=914 or len(allseed)!=306:raise Stop("EXPECTED_LINK_COUNTS_CHANGED")
    rec=[];miss=Counter();zero_dropped=0;ns=0;alive=0;sites=set();years=set();site_map=defaultdict(set)
    for k,r in mp.items():
        tokens=k.split("-");yr=integer(r["year"])
        if len(tokens)<3 or not tokens[0] or yr is None or not tokens[1].isdigit():raise Stop("INVALID_FOCAL_LABEL_FORMAT")
        cy=int(tokens[1])
        if cy<100:cy+=2000
        if cy!=yr+1:raise Stop("FOCAL_COHORT_YEAR_CONFLICT")
        site=site_codes[tokens[0]];sites.add(site);years.add(yr);site_map[c(r["site"])].add(site)
        seedlings=allseed.get(k,{})
        early=integer(r["slingCt"])
        if early is None or early<0 or early!=len(seedlings):raise Stop("EMERGENCE_DENOMINATOR_MISMATCH")
        if any(a.get(8) not in (0,1) for a in seedlings.values()):raise Stop("AGE8_STATUS_NOT_COMPLETE")
        late=sum(a[8] for a in seedlings.values());ns+=early;alive+=late
        h=number(r["hdCt.n"],"HEADS");rad=number(r["radius"],"RADIUS");op=number(r["matingPotential1"],"MATING_POTENTIAL")
        if rad==0:raise Stop("ZERO_RADIUS")
        values={"hdCt.n":h,"radius":rad,"matingPotential1":op}
        if any(v is None for v in values.values()):
            for field,v in values.items():
                if v is None:miss[field]+=1
            zero_dropped+=early==0;continue
        rec.append((site,yr,math.log1p(h),math.log(rad),math.log1p(op),early,late))
    receipt.update(source_circles=len(m),source_seedling_rows=len(s),canonical_site_count=len(sites),
        literal_mating_site_count=len(site_map),literal_site_labels_mapping_to_multiple_canonical=sum(len(v)>1 for v in site_map.values()),
        source_year_count=len(years),source_mating_years=sorted(years),orphan_seedling_circles=len(orphan),
        orphan_seedling_rows=orphrows,linked_seedlings=ns,source_age8_alive=alive,
        zero_found_circles=sum(integer(r["slingCt"])==0 for r in m),source_missing_fields=dict(miss),
        excluded_circles=len(m)-len(rec),excluded_source_zero_circles=zero_dropped,
        common_complete_circles=len(rec),complete_site_count=len({r[0] for r in rec}),
        complete_initial_found=sum(r[5] for r in rec),complete_age8_alive=sum(r[6] for r in rec))
    if len(sites)!=14 or len(years)!=7:raise Stop("CANONICAL_SITE_OR_YEAR_COUNT_MISMATCH")
    if ns!=914 or alive!=98:raise Stop("PINNED_OUTCOME_DENOMINATORS_CHANGED")
    if len(rec)<1000 or len({r[0] for r in rec})<12 or len({r[1] for r in rec})!=7:raise Stop("FIXED_COMMON_SUPPORT_STOP")
    return rec,sorted(years)

def fit(train,test,years,add,target):
    conditional=target=="conditional_fraction"
    idx=[2,3,4]+([7] if conditional else [])
    def raw(r,i):return math.log1p(r[5]) if i==7 else r[i]
    mu={i:statistics.mean(raw(r,i) for r in train) for i in idx}
    sd={i:statistics.pstdev(raw(r,i) for r in train) for i in idx}
    def x(r):
        q={i:(raw(r,i)-mu[i])/sd[i] if sd[i]>1e-12 else 0. for i in idx}
        return [1.,q[2],q[3]]+[float(r[1]==y) for y in years[1:]]+([q[7]] if conditional else [])+([q[4]] if add else [])
    def y(r):
        return r[6]/r[5] if conditional else math.log1p(r[5] if target=="initial" else r[6])
    X=[x(r) for r in train];n=len(X[0]);A=[[0.]*n for _ in range(n)];b=[0.]*n
    for z,r in zip(X,train):
        for i in range(n):
            b[i]+=z[i]*y(r)
            for j in range(n):A[i][j]+=z[i]*z[j]
    for i in range(1,n):A[i][i]+=1.
    beta=solve(A,b)
    pred=[max(0.,sum(v*w for v,w in zip(x(r),beta))) for r in test]
    if conditional:pred=[min(1.,p) for p in pred]
    return sum((y(r)-p)**2 for r,p in zip(test,pred))
def folds(rs,years,target):
    sites=sorted({r[0] for r in rs});out=[]
    conditional=target=="conditional_fraction"
    if len(rs)<(200 if conditional else 1000) or len(sites)<12:raise Stop("FIXED_FOLD_SUPPORT")
    for i,site in enumerate(sites):
        tr=[r for r in rs if r[0]!=site];te=[r for r in rs if r[0]==site]
        if len(te)<2 or len(tr)<(100 if conditional else 500):raise Stop("FIXED_FOLD_SUPPORT")
        a=fit(tr,te,years,False,target);b=fit(tr,te,years,True,target)
        n=len(te);out.append(dict(fold=i,n=n,M0_MSE=a/n,M1_MSE=b/n,gain=(a-b)/n))
    return out
def score(f):
    n=sum(x["n"] for x in f);a=sum(x["M0_MSE"]*x["n"] for x in f)/n;b=sum(x["M1_MSE"]*x["n"] for x in f)/n
    return a,b,a-b,(a-b)/a if a>0 else None
def summary(f):
    a,b,g,rel=score(f);wins=sum(x["gain"]>0 for x in f);rng=random.Random(20261202)
    boot=sorted(score(rng.choices(f,k=len(f)))[2] for _ in range(1000))
    return dict(M0_MSE=a,M1_MSE=b,gain=g,relative_mse_reduction=rel,site_folds=len(f),
      positive_site_folds=wins,equal_site_mean_gain=statistics.mean(x["gain"] for x in f),
      fixed_residual_site_bootstrap_95pct=[boot[24],boot[975]],
      decision="PREDICTIVE_INCREMENT" if g>0 and wins/len(f)>=.7 else "NO_SUPPORTED_INCREMENT",folds=f)
def evaluate(rs,years):
    first=folds(rs,years,"initial");late=folds(rs,years,"age8")
    if [(x["fold"],x["n"]) for x in first]!=[(x["fold"],x["n"]) for x in late]:raise Stop("STAGE_FOLD_MISMATCH")
    rng=random.Random(20261202);diffs=[]
    for _ in range(1000):
        ix=rng.choices(range(len(first)),k=len(first))
        a=score([first[i] for i in ix])[3];b=score([late[i] for i in ix])[3]
        if a is not None and b is not None:diffs.append(a-b)
    diffs.sort();delta=score(first)[3]-score(late)[3]
    o={"initial_found":summary(first),"age8_alive":summary(late),
       "relative_gain_early_minus_late":delta,
       "paired_fixed_residual_bootstrap_relative_gain_difference_95pct":[diffs[int(.025*len(diffs))],diffs[min(len(diffs)-1,int(.975*len(diffs)))]] if diffs else None,
       "paired_bootstrap_valid_draws":len(diffs)}
    sub=[r for r in rs if r[5]>0]
    try:o["conditional_surviving_fraction"]=dict(status="COMPLETE",n_circles=len(sub),**summary(folds(sub,years,"conditional_fraction")))
    except Stop as e:o["conditional_surviving_fraction"]=dict(status="SUPPORT_STOP",reason=str(e),n_circles=len(sub),sites=len({r[0] for r in sub}))
    return o
def run():
    d={"protocol":LOCK,"source_site_amendment":SITE_AMENDMENT,"status":"PENDING","raw_records_exported":False,"author_code_executed":False,"molecular_GxIxF_validated":False,"causal_effect_claimed":False,"missing_followup_imputed":False}
    try:
        subprocess.run(["git","merge-base","--is-ancestor",LOCK,"HEAD"],cwd=ROOT,check=True)
        subprocess.run(["git","merge-base","--is-ancestor",SITE_AMENDMENT,"HEAD"],cwd=ROOT,check=True)
        f=official_drum(HANDLES["ECH02"]);raw={k:pinned(f,k,v) for k,v in HASHES.items()}
        d["source_sha256"]=HASHES
        rs,years=prepare(rows(raw["mating_potential.csv"]),rows(raw["seedling_demography.csv"]),raw["aster_analysis.R"].decode("utf-8-sig"),raw["readme.txt"].decode("utf-8-sig"),d)
        d.update(evaluate(rs,years));d["status"]="ECH02A_COMPLETE"
    except Exception as e:d.update(status="ECH02A_SOURCE_OR_SUPPORT_STOP",reason=str(e)[:120] if isinstance(e,Stop) else type(e).__name__)
    return d
if __name__=="__main__":print(json.dumps(run(),indent=2))
