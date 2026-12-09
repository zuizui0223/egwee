#!/usr/bin/env python3
"""HELI02: observed seedling-to-flowering linkage, distinct from HELI01A.

Source-bound descriptive cohort analysis, frozen before cohort flowering
summaries. HELI01/A source/support stops stand; no change to support and no
prediction fit. Reuse same original-source blobs and source-only exclusion
of the plot with 51 labels. Fixed five-calendar-year horizon (not generations).
Include recorded new seedlings first measured in 2001 or later, whose plot
has records at each of six consecutive annual censuses t..t+5; <=2004
from the published 2009 end. No unknown/future years imputed. Track IDs.
Observed flowering = measured individual with positive recorded infl;
unrecorded flowering is not proof of biological immaturity. At age five,
separate measured, recorded dead, explicit missing, no row after an earlier
recorded death, no row without recorded death. Report first observed flowering
within years 1..5 and flowering at age five, including number of age-five
flowerers also observed earlier. No inference about compatible mates,
parentage, pollen transfer or causal effects of concentration.

New descriptive spatial question: in the same plot-cohort, does documented
age-five flowering retain the spatial extent of the recorded survivors, or
is flowering still more spatially concentrated than the recorded survivor
distribution would imply? For a stratum with n measured age-five individuals,
k recorded age-five flowerers and n_i measured age-five individuals in cell i,
uniformly choosing k from the n gives E[U]=sum_i(1-choose(n-n_i,k)/choose(n,k)),
E[pairs]=sum_i choose(n_i,2)*k*(k-1)/(n*(n-1)). Compare observed U and pairs
with these exact expectations. This is an explicitly descriptive allocation
reference, not a fit or independent confirmatory test. We do not pool
p-values over plot-cohort repetitions or assert exchangeability after size
variation. No imputation of unrecorded flowering, survival, or site labels.
Report all strata with recorded survivors, including k=0 and k=1; count how
many have k>=2 and informative spatial allocation (at least 2 occupied cells,
k<n, variable occupancy possible). Counts by habitat and age-five
flowering-support distribution are sufficient to decide if a future
stage-specific field test has support. No individual or subplot labels exported.
This is independent of Echinacea, not a new data-collection study.
"""
import json,math
from collections import Counter,defaultdict
from pathlib import Path
import run_heli01a_conditional_recruitment_coverage as h
ROOT=Path(__file__).resolve().parents[2]
HORIZON=5
def expected(counts,k):
    n=sum(counts)
    if k==0:return 0.,0.
    assert 1<=k<=n
    den=math.comb(n,k)
    u=sum(1-(math.comb(n-v,k)/den if n-v>=k else 0.) for v in counts)
    pair=(sum(v*(v-1)/2 for v in counts)*k*(k-1)/(n*(n-1))) if n>=2 else 0.
    return u,pair
def main():
    data,sd=h.read("HDP_survey.csv");plots,ps=h.read("HDP_plots.csv")
    check={};h.prepare(data,plots,check)
    assert check["source_profile"]["plants"]==8586 and check["source_only_grid_exclusion"]["plots"]==1
    grid=defaultdict(set);yrs=defaultdict(set);hist=defaultdict(dict);allids=defaultdict(set)
    for r in data:
        p=r["plot_id"];s=r["subplot"];i=r["plant_id"];y=int(r["year"])
        grid[p].add(s);yrs[p].add(y);allids[i].add((p,s))
        assert y not in hist[i]
        hist[i][y]=r
    bad={p for p,v in grid.items() if len(v)>50};assert len(bad)==1
    habitat={r["plot_id"]:r["habitat"] for r in plots}
    eligible=defaultdict(list)
    for i,rs in hist.items():
        p,s=next(iter(allids[i]))
        if p in bad:continue
        years=[y for y,r in rs.items() if r["census_status"].strip().lower()=="measured"]
        if not years:continue
        t=min(years);r=rs[t]
        if t<2001 or not h.boolean(r["recorded_sdlg"]):continue
        if not set(range(t,t+HORIZON+1))<=yrs[p]:continue
        eligible[p,t].append((i,s))
    state=Counter();first_age=Counter();byhab=defaultdict(Counter);bycohort=[]
    for (p,t),entries in sorted(eligible.items()):
        z=Counter();survive=Counter();flower=Counter()
        for i,s in entries:
            rs=hist[i]
            fl=[];dead_before=False
            for age in range(1,HORIZON+1):
                r=rs.get(t+age)
                if r is None:continue
                st=r["census_status"].strip().lower()
                if age<HORIZON and st=="dead":dead_before=True
                v=h.num(r["infl"])
                if st=="measured" and v is not None and v>0:fl.append(age)
            if fl:
                z["ever_flowered"]+=1
                first_age[min(fl)]+=1
            last=rs.get(t+HORIZON)
            st=last["census_status"].strip().lower() if last is not None else ("absent_after_recorded_death" if dead_before else "absent_without_recorded_death")
            z[st]+=1;state[st]+=1
            if st=="measured":
                survive[s]+=1
                if fl:z["measured_ever_flowered"]+=1
                if HORIZON in fl:
                    flower[s]+=1
                    if min(fl)<HORIZON:z["age5_flowered_earlier"]+=1
            if fl and st!="measured":z["ever_flowered_not_measured_age5"]+=1
        n=sum(survive.values());k=sum(flower.values())
        u=len(flower);pairs=sum(v*(v-1)//2 for v in flower.values())
        eu,ep=expected(list(survive.values()),k) if n else (0.,0.)
        # Variable occupancy possible for k>=2 and a genuine choice:
        # exact min/max coverage using largest cell capacities and number of cells.
        cs=sorted(survive.values(),reverse=True);mn=0;rem=k
        for c in cs:
            if rem<=0:break
            rem-=c;mn+=1
        mx=min(k,len(cs))
        info=(k>=2 and mn<mx)
        z.update(initial=len(entries),age5_survivor_cells=len(survive),age5_flowerers=k,
                 age5_flowering_cells=u,age5_flowering_pairs=pairs)
        assert sum(z[k] for k in ("measured","dead","missing","absent_after_recorded_death","absent_without_recorded_death"))==len(entries)
        byhab[habitat[p]].update(z)
        bycohort.append(dict(habitat=habitat[p],cohort_year=t,initial=len(entries),
            measured_age5=n,ever_flowered=z["ever_flowered"],measured_ever_flowered=z["measured_ever_flowered"],
            flowerers_age5=k,age5_survivor_cells=len(survive),age5_flowering_cells=u,
            age5_flowering_pairs=pairs,expected_flowering_cells=eu,expected_flowering_pairs=ep,
            informative_allocation=info,age5_status_counts={k:z[k] for k in ("measured","dead","missing","absent_after_recorded_death","absent_without_recorded_death")}))
    totals=Counter()
    for z in byhab.values():totals.update(z)
    for v in bycohort:assert v["age5_flowering_cells"]<=v["age5_survivor_cells"] and v["flowerers_age5"]<=v["measured_age5"]
    out={"status":"HELI02_DESCRIPTIVE_COMPLETE","model_fitted":False,"original_HELI01A_stop_preserved":True,
        "independent_field_collection":False,"source_publication":"10.1002/ecy.4174","sources":{"HDP_survey.csv":sd,"HDP_plots.csv":ps},
        "cohort_horizon_years":HORIZON,"eligible_cohorts":len(eligible),"plots":len({p for p,t in eligible}),
        "totals":dict(totals),"by_habitat":{k:dict(v) for k,v in byhab.items()},
        "first_recorded_flowering_age_counts":dict(sorted(first_age.items())),
        "age5_status_counts":dict(state),
        "cohorts_with_age5_flowerers":sum(z["flowerers_age5"]>0 for z in bycohort),
        "cohorts_with_at_least_two_age5_flowerers":sum(z["flowerers_age5"]>=2 for z in bycohort),
        "informative_allocation_cohorts":sum(z["informative_allocation"] for z in bycohort),
        "informative_allocation_plots":len({p for ((p,t),v) in zip(sorted(eligible),bycohort) if v["informative_allocation"]}),
        "observed_age5_flowering_cells":sum(z["age5_flowering_cells"] for z in bycohort),
        "expected_age5_flowering_cells":sum(z["expected_flowering_cells"] for z in bycohort),
        "observed_age5_flowering_pairs":sum(z["age5_flowering_pairs"] for z in bycohort),
        "expected_age5_flowering_pairs":sum(z["expected_flowering_pairs"] for z in bycohort),
        "cohort_level_rows":bycohort,"raw_records_exported":False,"no_causal_or_independent_inference":True}
    assert totals["initial"]==sum(state.values())
    assert totals["ever_flowered"]==sum(first_age.values())
    outdir=ROOT/"source_receipt";outdir.mkdir(exist_ok=True)
    (outdir/"heli02.json").write_text(json.dumps(out,indent=2)+"\n")
    print(json.dumps(out,indent=2))
if __name__=="__main__":main()
