#!/usr/bin/env python3
"""RICH01A — exact cohort/year/age-eight correspondence, no outcome model.
Known prior: RICH01 retrieved published version 23808870.v1 and found 883/914
literal slingCd matches. This follow-up freezes source-pinned key checks before
reading year/status agreement. No new effect estimates, no guessed remapping.
Distance is a candidate baseline variable; later leaf counts and density
averaged over years of survival are not baseline covariates.
"""
import json, hashlib, re, io
from collections import Counter, defaultdict
from pathlib import Path
from audit_echinacea_author_semantics import official_drum,pinned,rows
from audit_echinacea_longterm_sources import get,js
from audit_ech02_focal_circle_join import HASHES,c,integer,missing
from run_ech02a_stage_transfer import canonical_sites
ROOT=Path(__file__).resolve().parents[2]
FIG="https://api.figshare.com/v2/articles/23808870/versions/1"
NEW_HASH="cf5da5fe88e5319742484b80e2c1b9f1f8e4652765e0038cb9012ad4b464c20a"
CODE_HASH="52fb47cb71373cd1f5c6eb5e175334759e2e22dde4cac77dd466309412594f27"

def integer_required(x):
    v=integer(x)
    if v is None:raise ValueError("missing integer")
    return v
def grouped(rows0):
    d=defaultdict(list)
    for r in rows0:
        key=c(r["slingCd"])
        if missing(key):raise ValueError("missing seedling ID")
        d[key].append(r)
    return d
def person(rows0):
    co={integer_required(r["slingYr"]) for r in rows0}
    if len(co)!=1:raise ValueError("inconsistent within-ID cohort")
    co=next(iter(co));years={}
    for r in rows0:
        yr=integer_required(r["year"])
        if yr in years:raise ValueError("duplicate individual-year")
        if yr<co:raise ValueError("observation precedes cohort")
        ld=integer_required(r["newLD"])
        if ld not in (0,1):raise ValueError("invalid revised LD")
        years[yr]=ld
    return co,years
def source(m,name,h):
    f=[f for f in m["files"] if f["name"]==name]
    if len(f)!=1:raise ValueError("file identity")
    raw,_=get(f[0]["download_url"])
    if len(raw)!=f[0]["size"] or hashlib.sha256(raw).hexdigest()!=h:raise ValueError("pinned file mismatch")
    return raw
def run():
    out={"status":"RICH01A_PENDING","no_model_fitted":True,"raw_records_exported":False,
         "exact_candidate_only":True,"outcome_concentration_recomputed":False,
         "new_csv_sha256":NEW_HASH,"source_code_pdf_sha256":CODE_HASH}
    m=js(FIG)
    if m.get("id")!=23808870 or m.get("doi")!="10.6084/m9.figshare.23808870.v1":raise ValueError("DOI mismatch")
    data=rows(source(m,"data.csv",NEW_HASH))
    # The deposited R analysis is a PDF. Inspect searchable code tokens only;
    # never execute third-party R code or read/interpret plotted results.
    try:
        from pypdf import PdfReader
        text="\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(source(m,"age_model_final.pdf",CODE_HASH))).pages)
        # Whitelist R expressions, no raw text or raw values exported.
        flat=re.sub(r"\s+"," ",text)
        out["author_code_tokens"]={"distMat1_occurrences":len(re.findall(r"\bdistMat1\b",flat)),
          "log_distMat1_occurrences":len(re.findall(r"log\s*\(\s*(?:[A-Za-z0-9_.]+\$)?distMat1\b",flat)),
          "lwd_occurrences":len(re.findall(r"\blwd\b",flat)),"max_fl_occurrences":len(re.findall(r"\bmax\.fl\b",flat)),
          "slingCd_occurrences":len(re.findall(r"\bslingCd\b",flat)),
          "newLD_occurrences":len(re.findall(r"\bnewLD\b",flat)),
          "maternal_distance_words_near_distMat1":bool(re.search(r"(?:maternal|mother|distance).{0,100}distMat1|distMat1.{0,100}(?:maternal|mother|distance)",flat,re.I))}
    except Exception as e:
        out["author_code_token_stop"]=type(e).__name__
    f=official_drum("11299/227155")
    mating=rows(pinned(f,"mating_potential.csv",HASHES["mating_potential.csv"]))
    old=rows(pinned(f,"seedling_demography.csv",HASHES["seedling_demography.csv"]))
    rcode=pinned(f,"aster_analysis.R",HASHES["aster_analysis.R"]).decode("utf-8-sig")
    audit={}
    sites=canonical_sites(mating,rcode,audit)
    circles={c(r["focalCd"]) for r in mating}
    old=grouped([r for r in old if c(r["focalCd"]) in circles])
    new=grouped(data)
    common=sorted(set(old)&set(new))
    assert (len(old),len(new),len(common),len(data))==(914,886,883,10950)
    out["source_counts"]={"old_linked":len(old),"new":len(new),"common":len(common),"old_only":len(old)-len(common),"new_only":len(new)-len(common)}
    od={k:person(v) for k,v in old.items()}
    nd={k:person(v) for k,v in new.items()}
    out["all_source_age8"]={}
    for label,d in (("legacy",od),("richardson",nd)):
        alive=Counter("alive" if yr.get(co+8)==1 else "dead" if yr.get(co+8)==0 else "missing" for co,yr in d.values())
        out["all_source_age8"][label]=dict(alive)
    yrmatch=0;cohort_mismatch=0;annual=Counter();age8=Counter();age0=Counter()
    agree_dist=Counter();dist_values=[];site_map=defaultdict(set);rev_map=defaultdict(set);ambig_site=0
    matched_circles=set();common_by_siteyear=defaultdict(set)
    old_noncommon_age8=Counter()
    for k in set(old)-set(new):
        co,y=od[k];old_noncommon_age8[str(y.get(co+8,"missing"))]+=1
    out["legacy_unmatched_age8_status_counts"]=dict(old_noncommon_age8)
    for k in common:
        oc,oy=od[k];nc,ny=nd[k]
        circ={c(r["focalCd"]) for r in old[k]}
        if len(circ)!=1:raise ValueError("legacy multi-circle ID")
        circ=next(iter(circ));matched_circles.add(circ)
        code=sites[circ.split("-")[0]]
        new_site={c(r["site"]) for r in new[k] if not missing(r["site"])}
        if len(new_site)!=1:ambig_site+=1
        else:
            ns=next(iter(new_site));site_map[code].add(ns);rev_map[ns].add(code)
        if oc!=nc:cohort_mismatch+=1;continue
        common_by_siteyear[(code,oc)].add(circ)
        for yr in set(oy)&set(ny):
            annual[str(oy[yr])+str(ny[yr])]+=1
            yrmatch+=1
        for age,ct in ((0,age0),(8,age8)):
            ct[str(oy.get(oc+age,"missing"))+"->"+str(ny.get(nc+age,"missing"))]+=1
        vals=set()
        bad=False
        for r in new[k]:
            try:
                v=float(c(r["distMat1"]))
                if not (0<=v<float("inf")):bad=True
                else:vals.add(v)
            except ValueError:bad=True
        if bad or len(vals)!=1:
            agree_dist["invalid_or_nonconstant"]+=1
        else:
            v=next(iter(vals));dist_values.append(v)
            agree_dist["constant_nonnegative"]+=1
            agree_dist["zero" if v==0 else "positive"]+=1
    out.update(cohort_mismatches=cohort_mismatch,shared_individual_year_records=yrmatch,
        annual_status_pair_counts=dict(annual),age0_status_pairs=dict(age0),age8_status_pairs=dict(age8),
        age8_complete_matched=sum(age8[k] for k in ("0->0","0->1","1->0","1->1")),
        age8_disagreement=age8["0->1"]+age8["1->0"],
        matched_legacy_circles=len(matched_circles),matched_site_year_count=len(common_by_siteyear),
        source_site_mapping={"legacy_sites_represented":len(site_map),"richardson_sites_represented":len(rev_map),
          "legacy_sites_with_multiple_new_labels":sum(len(v)>1 for v in site_map.values()),
          "new_labels_with_multiple_legacy_sites":sum(len(v)>1 for v in rev_map.values()),
          "ambiguous_individual_site_rows":ambig_site},
        distance_candidate_counts=dict(agree_dist),
        distance_candidate_numeric_range=[min(dist_values),max(dist_values)] if dist_values else None)
    out["status"]="RICH01A_LINKAGE_AUDIT_COMPLETE"
    out["distance_adjusted_model_authorized"]=False
    return out
if __name__=="__main__":
    p=ROOT/"source_receipt/rich01a.json";p.parent.mkdir(exist_ok=True)
    try:d=run()
    except Exception as e:d={"status":"RICH01A_SOURCE_OR_KEY_STOP","reason":type(e).__name__,"no_model_fitted":True,"raw_records_exported":False,"distance_adjusted_model_authorized":False}
    p.write_text(json.dumps(d,indent=2)+"\n");print(json.dumps(d,indent=2))
