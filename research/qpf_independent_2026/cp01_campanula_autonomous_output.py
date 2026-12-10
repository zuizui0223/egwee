#!/usr/bin/env python3
"""CP01 historical descriptive calculation; no lifetime reproductive or Ne estimates.
Inputs: Inoue 1988 Tables 1/2 and izu-core historical transcription of
Inoue 1990 Table 1, fixation-index derived t. See protocol for provenance.
"""
import json
from statistics import mean
from math import isclose

# site, n, 0, 1-9, 10-99, >=100, mean, SD min/max, flowers, capsules, t
ROWS=[
("Chiba",46,35,8,1,2,10,42.2,42.2,73,4,[.644,.733,.742,.757]),
("Oshima",39,30,5,3,1,8,24.5,24.5,80,9,[.624,.758]),
("Toshima",20,0,0,0,20,649.6,273.8,273.8,48,48,[.535]),
("Niijima",39,0,0,2,37,588.7,434.6,434.6,136,136,[.458,.566]),
("Kozushima",24,0,0,1,23,368.6,240.5,240.5,46,45,[.366]),
("Miyake",46,6,1,13,26,136.7,118.7,118.7,139,126,[.157]),
("Hachijo",37,0,1,4,32,210.2,133.2,133.7,99,96,[.169,.236,.251]),
]

def idx(mu, sd, coefficient):
    return 1/(1+coefficient*(sd/mu)**2)

def row(x):
    site,n,z,l,m,h,mu,sd0,sd1,flowers,caps,t=x
    assert z+l+m+h==n
    central=idx(mu,sd0,(n-1)/n)
    low=idx(mu-.05,sd1+.05,1)
    high=idx(mu+.05,sd0-.05,(n-1)/n)
    # Independent moment identity: sum x_i^2 = n mean^2 + (n-1) sample SD^2.
    assert isclose(central,(n*mu)**2/(n*(n*mu*mu+(n-1)*sd0*sd0)),abs_tol=1e-12)
    assert low<=central<=high<=(n-z)/n+1e-12
    return dict(site=site,n=n,seed_positive=(n-z)/n,seed_ge10=(m+h)/n,
                seed_ge100=h/n,capsule_fraction=caps/flowers,mean_seeds=mu,
                seed_output_effective_fraction_sample_sd=central,
                seed_output_effective_fraction_range=[low,high],
                seed_output_equivalent_count_range=[n*low,n*high],
                t_estimates=t,t_region_mean=mean(t),ideal_Ne_N=(1+mean(t))/2)

def group(rows):
    def span(k):return [min(r[k] for r in rows),max(r[k] for r in rows)]
    return dict(n_sites=len(rows),plants=sum(r["n"] for r in rows),
                plant_positive_range=span("seed_positive"),ge10_range=span("seed_ge10"),
                ge100_range=span("seed_ge100"),
                effective_fraction_range=[min(r["seed_output_effective_fraction_range"][0] for r in rows),
                                          max(r["seed_output_effective_fraction_range"][1] for r in rows)],
                site_equal_effective_fraction=mean(r["seed_output_effective_fraction_sample_sd"] for r in rows))

def main():
    assert idx(100,0,1)==1
    assert isclose(idx(2,2,1),.5)
    rows=[row(x) for x in ROWS]
    assert sum(r["n"] for r in rows)==251
    assert sum(len(r["t_estimates"]) for r in rows)==14
    assert all(r["seed_positive"]>=r["seed_ge10"]>=r["seed_ge100"] for r in rows)
    groups=dict(SI_majority=group(rows[:2]),SC_five=group(rows[2:]),
                SC_north=group(rows[2:5]),SC_south=group(rows[5:]))
    return dict(status="CP01_PUBLISHED_SUMMARY_DESCRIPTIVE_COMPLETE",
                total_plants=251,rows=rows,groups=groups,
                source_boundary="historical aggregate seed/capsule and fixation-index t; not individual Ne or cohort parentage")
if __name__=="__main__":
    print(json.dumps(main(),indent=2,sort_keys=True))
