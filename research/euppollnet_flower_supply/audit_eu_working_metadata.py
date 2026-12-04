#!/usr/bin/env python3
"""Audit author long-form working metadata design field coverage, no biological effects."""
import csv,io,json,re
from collections import Counter,defaultdict
from audit_gr02b_source_grain import fetch,RAW
def main():
    b=fetch(RAW+"Data/Working_files/Metadata.csv")
    r=csv.DictReader(io.StringIO(b.decode("utf-8-sig"),newline=""))
    assert set(r.fieldnames)=={"Study_id","Metadata_fields","Metadata_info"}
    data=defaultdict(lambda:defaultdict(list))
    for row in r:
        key=row["Metadata_fields"].strip()
        data[row["Study_id"].strip()][key].append(row["Metadata_info"].strip())
    def real(x):return x.strip().lower() not in ("","na","nan","none","null","n/a")
    names=["Sampling_rounds","Sampling_sites","Sampling_time_details","Sampling_time_species_round_min","Sampling_time_total_min","Sampling_area_details","Sampling_area_species_m2","Sampling_area_total_m2"]
    present={n:sum(any(real(x) for x in v.get(n,[])) for v in data.values()) for n in names}
    # Source metadata contains textual study-level values only; no zero survey roster.
    out={"status":"WORKING_METADATA_COVERAGE_ONLY","source_study_labels":len(data),"nonmissing_study_level_fields":present,"zero_survey_rosters_verified":0,"model_admission":False}
    with open("eu_working_metadata_aggregate.json","w") as f:json.dump(out,f,indent=2)
    print("EU_WORKING_METADATA "+json.dumps(out,sort_keys=True),flush=True)
if __name__=="__main__":main()
