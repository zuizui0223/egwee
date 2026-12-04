#!/usr/bin/env python3
"""GR02C source measurement and exact-key reconciliation; aggregate only."""
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,date
from decimal import Decimal, InvalidOperation
import argparse,csv,io,json,hashlib,math,re,urllib.parse,zipfile
from openpyxl import load_workbook
from audit_gr02b_source_grain import fetch,RAW,COMMIT,ZIP,SHA,norm
from audit_gr02_original_sources import get

def missing(v):
    return v is None or str(v).strip().lower() in ("","na","n/a","nan","none","null")
def number(v):
    try:
        x=Decimal(str(v).strip())
        return x if x.is_finite() else None
    except (InvalidOperation,ValueError): return None
def intv(v):
    n=number(v)
    return int(n) if n is not None and n==n.to_integral_value() else None
def dt(v):
    if isinstance(v,(date,datetime)): return v.strftime("%Y-%m-%d")
    for fmt in ("%d/%m/%Y","%d.%m.%Y","%Y-%m-%d","%Y-%m-%d %H:%M:%S","%d-%m-%Y"):
        try: return datetime.strptime(str(v).strip(),fmt).date().isoformat()
        except ValueError: pass
    return None
def key(r,d):
    g=intv(r.get("Id")); w=intv(r.get("capture_window")); t=dt(r.get(d))
    return (g,t,w) if g is not None and t is not None and w is not None and 1<=w<=10 else None
def plant(v):
    s=str(v).strip().casefold()
    return s if s in {"carrot","radish","sainfoin","comfrey"} else None
def csvdata(z,path):
    return csv.DictReader(io.StringIO(z.read(path).decode("utf-8-sig"),newline=""))
def xlsxdata(z,path):
    w=load_workbook(io.BytesIO(z.read(path)),read_only=True,data_only=True)
    r=iter(w["raw_sampling_data"].values); h=list(next(r)); rows=[dict(zip(h,x)) for x in r];w.close();return rows
def taxon(v):
    return "_".join(str(v).strip().split()) if not missing(v) else None
def zurich():
    b=get(ZIP); assert hashlib.sha256(b).hexdigest()==SHA
    out=Counter()
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        raw=xlsxdata(z,"05_field_data/raw_sampling_data.xlsx")
        assert len(raw)==670
        rawkeys=Counter(); observed={}
        for r in raw:
            k=key(r,"capture_period")
            if k is None: out["raw_invalid_key"]+=1;continue
            rawkeys[k]+=1
            d=number(r.get("duration_timewindow_min")); n=intv(r.get("n_observers")); e=number(r.get("total_sampling_effort_min"))
            if d is None or n is None or e is None:
                out["raw_missing_or_invalid_effort"]+=1;continue
            if d<=0 or n<=0 or e<=0 or d>60 or e>d*n:
                out["raw_effort_outside_rule"]+=1;continue
            out["raw_valid_effort"]+=1
            if e!=d*n: out["raw_observer_minutes_not_elapsed_times_observers"]+=1
            flowers={}
            for p in ("carrot","radish","sainfoin","comfrey"):
                x=intv(r.get("n_flowers_"+p))
                if x is None or x<0: out["raw_invalid_flower_plant_windows"]+=1
                elif x==0: out["raw_zero_flower_plant_windows"]+=1
                else: flowers[p]=x;out["raw_positive_flower_plant_windows"]+=1
            observed[k]=flowers
        out["raw_unique_keys"]=len(rawkeys);out["raw_duplicate_keys"]=sum(v>1 for v in rawkeys.values())
        if out["raw_duplicate_keys"] or out["raw_invalid_key"]: raise ValueError("RAW_ROSTER_KEY_STOP")
        checklist=list(csvdata(z,"04_taxonomic_data/taxa_checklist.csv"))
        tc=Counter(taxon(r.get("taxon")) for r in checklist)
        out["checklist_taxon_labels"]=len(tc);out["checklist_duplicate_or_missing"]=sum(v>1 or k is None for k,v in tc.items())
        tr=csvdata(z,"06_trait_data/individual_traits.csv"); captures=Counter(); trait_groups=Counter()
        for r in tr:
            out["individual_rows"]+=1
            k=key(r,"capture_date"); p=plant(r.get("phytometer_plant")); t=taxon(r.get("taxon"))
            if k is None or p is None or t is None: out["individual_invalid_key"]+=1;continue
            if k not in rawkeys: out["individual_no_raw_window"]+=1
            if k not in observed: out["individual_no_valid_effort_window"]+=1
            elif p not in observed[k]: out["individual_no_positive_flower"]+=1
            if t not in tc: out["individual_taxon_not_checklist"]+=1
            captures[(k,p,t)]+=1;trait_groups[(k,p)]+=1
        m=csvdata(z,"06_trait_data/species_temporal_flower_visitation_matrix.csv")
        tax=[v for v in m.fieldnames if v not in ("Id","capture_date","capture_window","phytometer_plant")]
        out["matrix_taxon_columns"]=len(tax);out["matrix_taxon_not_checklist"]=len(set(tax)-set(tc))
        out["checklist_taxon_not_matrix"]=len(set(tc)-set(tax))
        matrixkeys=Counter(); positivegroups=set(); raw_positive_keys={(k,p) for k,fs in observed.items() for p in fs}
        for r in m:
            out["matrix_rows"]+=1
            k=key(r,"capture_date");p=plant(r.get("phytometer_plant"))
            if k is None or p is None: out["matrix_invalid_key"]+=1;continue
            kp=(k,p);matrixkeys[kp]+=1
            inraw=k in rawkeys; inadmit=kp in raw_positive_keys
            out["matrix_rows_in_raw_window" if inraw else "matrix_rows_outside_raw_window"]+=1
            if inadmit: out["matrix_rows_valid_effort_positive_flower"]+=1
            total=0; bad=0; diff=0
            for t in tax:
                n=intv(r.get(t))
                if n is None or n<0: bad+=1;continue
                total+=n
                diff+=n!=captures.get((k,p,t),0)
            out["matrix_invalid_numeric_cells"]+=bad
            out["matrix_cells_disagree_individual_counts"]+=diff
            if diff: out["matrix_rows_disagree_individual_counts"]+=1
            if bad: out["matrix_rows_invalid_cells"]+=1
            elif total==0:
                out["matrix_zero_capture_rows"]+=1
                if inadmit: out["zero_capture_valid_effort_positive_flower"]+=1
            else:
                positivegroups.add(kp)
                if not inraw:out["nonzero_matrix_rows_outside_raw_window"]+=1
            if inadmit and not bad and total==trait_groups.get(kp,0):out["valid_effort_positive_flower_total_reconciled"]+=1
        out["matrix_unique_keys"]=len(matrixkeys);out["matrix_duplicate_keys"]=sum(v>1 for v in matrixkeys.values())
        out["positive_flower_effort_keys_not_matrix"]=len(raw_positive_keys-set(matrixkeys))
        out["individual_keys_not_matrix"]=len(set(trait_groups)-set(matrixkeys))
        out["individual_taxon_rows_not_matrix_taxon"]=sum(n for (_,_,t),n in captures.items() if t not in tax)
        out["matrix_positive_keys_not_individual"]=len(positivegroups-set(trait_groups))
        seedheaders={}
        # Schema only. Never inspect seed/fruit outcome values.
        for f in z.namelist():
            if f.startswith("07_pollination_success/") and f.endswith(".csv"):
                rd=csvdata(z,f);seedheaders[f.split("/")[-1]]=rd.fieldnames
        return {"counts":dict(out),"seed_fruit_headers":seedheaders,
                "cross_plant_effort_allocation_verified":False,"zero_survey_interpretation_verified":False,
                "model_admission":False}
EFF={"samplingeffortminutes","samplingeffort","effort","duration","durationminutes","samplingduration","samplingdurationminutes","effortminutes","observationminutes","observedminutes","observationduration","observationdurationminutes","minutes","minute","min","durationmin","samplingtime"}
SITE={"siteid","site","locality","plotid","plot","networkid","location","transectid"}
PLANT={"plantspecies","plantgensp","plantacceptedname","plantoriginalname","plant","plantname","plantid"}
FREQ={"frequency","interaction","interactions","count","visits","numberofvisits","visitfrequency","abundance"}
def eu_file(path):
    try:
        b=fetch(RAW+urllib.parse.quote(path,safe="/"))
        assert len(b)<=25*1024*1024
        r=csv.DictReader(io.StringIO(b.decode("latin1"),newline=""))
        h=r.fieldnames or []
        ns={norm(x):x for x in h}
        ef=[x for x in h if norm(x) in EFF]
        has_site=bool(SITE&ns.keys()); has_plant=bool(PLANT&ns.keys()); has_time=("date" in ns or {"year","month","day"}<=ns.keys())
        fr=[x for x in h if norm(x) in FREQ]
        o={"path":path,"status":"PROFILE_READ","candidate_effort_headers":ef,"has_exact_site":has_site,"has_exact_plant":has_plant,"has_exact_date":has_time,"candidate_frequency_headers":fr}
        ec={x:Counter() for x in ef}; fc={x:Counter() for x in fr};rows=0
        for a in r:
            rows+=1
            for x,c in ec.items():
                v=a.get(x);n=number(v)
                c["missing" if missing(v) else "invalid" if n is None or n<0 else "zero" if n==0 else "positive"]+=1
            for x,c in fc.items():
                v=a.get(x);n=number(v)
                c["missing" if missing(v) else "invalid" if n is None or n<0 else "zero" if n==0 else "positive"]+=1
        o.update(rows=rows,effort_profiles={x:dict(c) for x,c in ec.items()},frequency_profiles={x:dict(c) for x,c in fc.items()})
        return o
    except Exception as ex: return {"path":path,"status":"PROFILE_STOP","error_type":type(ex).__name__}
def eu():
    tree=json.loads(fetch("https://api.github.com/repos/joseblanuza/EuPPollNet/git/trees/"+COMMIT+"?recursive=1"))
    assert not tree.get("truncated")
    paths=sorted(x["path"] for x in tree["tree"] if x["type"]=="blob" and re.fullmatch(r"Data/1_Raw_data/[^/]+/Interaction_data\.csv",x["path"],re.I))
    assert len(paths)==39
    with ThreadPoolExecutor(max_workers=6) as pool: rr=list(pool.map(eu_file,paths))
    valid=[x for x in rr if x["status"]=="PROFILE_READ"]
    effort=[x for x in valid if x["candidate_effort_headers"]]
    positive=[x for x in effort if any(c.get("positive",0)>0 for c in x["effort_profiles"].values())]
    full=[x for x in positive if x["has_exact_site"] and x["has_exact_plant"] and x["has_exact_date"] and x["candidate_frequency_headers"]]
    zero=[x for x in full if any(c.get("zero",0)>0 for c in x["frequency_profiles"].values())]
    return {"n_files":39,"n_read":len(valid),"n_exact_effort_candidate":len(effort),"n_effort_positive":len(positive),
            "n_effort_positive_site_plant_date_frequency":len(full),"n_above_with_explicit_zero_frequency":len(zero),
            "candidate_profiles":rr,"eligible_complete_survey_programmes_verified":0,"model_admission":False}
def main():
    p=argparse.ArgumentParser();p.add_argument("source",choices=["EU","ZURICH"]);a=p.parse_args()
    o={"source":a.source,"status":"SOURCE_MEASUREMENT_AUDIT_ONLY","effect_estimated":False}
    try: o.update(eu() if a.source=="EU" else zurich())
    except Exception as ex: o.update(status="SOURCE_STOP",error_type=type(ex).__name__)
    with open("gr02c_"+a.source+".json","w") as f:json.dump(o,f,indent=2,sort_keys=True)
    # Include only aggregate profiling counts in log; safe candidate column names in artifact.
    safe={k:v for k,v in o.items() if k!="candidate_profiles"}
    print("GR02C_RESULT "+json.dumps(safe,sort_keys=True),flush=True)
if __name__=="__main__":main()
