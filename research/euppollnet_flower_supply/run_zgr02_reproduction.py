#!/usr/bin/env python3
"""ZGR02 same-programme held-out reproductive prediction, aggregate only."""
import csv,io,json,math,zipfile,hashlib
from collections import defaultdict,Counter
import numpy as np
from audit_gr02c_measurement import get,ZIP,SHA,xlsxdata,csvdata,key,plant,taxon,number,intv,missing
from audit_gr02b_source_grain import fetch

AUTH="https://raw.githubusercontent.com/mrejichacko/BetterBlooms/d6361f6874398e797322afe07a8fea85a3c7e927/"
P=("carrot","radish","sainfoin","comfrey")
BEE={"apidae","andrenidae","colletidae","halictidae","megachilidae","melittidae","stenotritidae"}
def ext(path,col):
    s=fetch(AUTH+path).decode("utf-8-sig")
    d={}
    for r in csv.DictReader(io.StringIO(s),delimiter=";"):
        g=intv(r["Id"]);v=number(r[col])
        if g is None or g in d: raise ValueError("ENV_KEY_STOP")
        d[g]=float(v) if v is not None else None
    return d
def flag(v):
    if missing(v):return False
    n=intv(v)
    if n in (0,1):return bool(n)
    s=str(v).strip().casefold()
    if s in ("true","yes","x"):return True
    if s in ("false","no"):return False
    raise ValueError("UNKNOWN_EXCLUSION_FLAG")
def harvest(z):
    raw=xlsxdata(z,"05_field_data/raw_sampling_data.xlsx")
    assert len(raw)==670
    roster={};exposure=defaultdict(lambda:[0.,0.]);c=Counter()
    for r in raw:
        k=key(r,"capture_period");assert k and k not in roster
        d=number(r["duration_timewindow_min"]);n=intv(r["n_observers"]);e=number(r["total_sampling_effort_min"])
        assert d is not None and n is not None and e is not None and 0<d<=60 and n>0 and 0<e<=d*n
        fs={}
        for p in P:
            f=intv(r["n_flowers_"+p])
            if f is None or f<=0:continue
            fs[p]=f;exposure[k[0],p][0]+=float(e);exposure[k[0],p][1]+=float(e)*f
        roster[k]=fs
    labels={}
    for r in csvdata(z,"04_taxonomic_data/taxa_checklist.csv"):
        t=taxon(r["taxon"]);assert t and t not in labels
        fam=str(r["family"]).strip().casefold();order=str(r["order"]).strip().casefold()
        grp=str(r["pollinator_group"]).strip().casefold()
        if order=="hymenoptera" and fam in BEE: g=2 if t.casefold()=="apis_mellifera" else 0
        elif order=="diptera" and fam=="syrphidae":g=1
        elif order=="coleoptera" or (order=="hymenoptera" and grp in {"wasps","other_aculeata"}):g=2
        else:g=None
        labels[t]=g
    assert len(labels)==167
    cap=defaultdict(lambda:np.zeros(3,dtype=int))
    for r in csvdata(z,"06_trait_data/individual_traits.csv"):
        c["individual_rows"]+=1;k=key(r,"capture_date");p=plant(r["phytometer_plant"]);t=taxon(r["taxon"])
        assert k and p in P and t in labels
        if k not in roster:c["no_roster"]+=1;continue
        if p not in roster[k]:c["no_positive_flower"]+=1;continue
        if intv(r["adult"])!=1 or intv(r["nectar_robber"])!=0:c["not_adult_legitimate"]+=1;continue
        g=labels[t]
        if g is None:c["unclassified_nonfocal"]+=1;continue
        cap[k[0],p][g]+=1;c["admitted_captures"]+=1
    assert c["individual_rows"]==5794 and c["no_roster"]==27 and c["no_positive_flower"]==6
    features={}
    for k,(e,f) in exposure.items():
        if e<=0:continue
        a=cap[k];n=int(a.sum())
        features[k]=[math.log1p(e),math.log1p(f/e),math.log1p(60*n/e),float(n==0),float(a[0]/n) if n else 0.,float(a[1]/n) if n else 0.]
    return features,dict(c)
FILES={
"carrot":("daucus_carota_seed_set.csv","n_seeds",None,"exclude"),
"radish":("raphanus_sativus_fruit_set.csv","n_flowers_with_fruits","n_flowers_without_fruits",None),
"sainfoin":("onobrychis_viciifolia_fruit_set.csv","n_flowers_with_fruits","n_flowers_without_fruits",None),
"comfrey":("symphytum_officinale_fruit_set.csv","n_flowers_with_seeds","n_flowers_without_seeds","excluded")}
def response(z,p):
    file,a,b,f=FILES[p];rows=csvdata(z,"07_pollination_success/"+file)
    out=Counter();acc=defaultdict(lambda:[0,0]);carrot=defaultdict(list)
    for r in rows:
        out["source_rows"]+=1;g=intv(r["Id"])
        if g is None:out["invalid_garden"]+=1;continue
        if g==39 or (p=="sainfoin" and g in {19,28,52}):out["author_garden_exclusion"]+=1;continue
        if f and flag(r[f]):out["explicit_exclusion"]+=1;continue
        if p=="sainfoin" and (intv(r["n_inflorescences_assessed"]) or 0)<=0:out["no_assessed_inflorescence"]+=1;continue
        v=intv(r[a]);w=intv(r[b]) if b else 0
        if v is None or w is None or v<0 or w<0 or (b and v+w==0):out["invalid_or_zero_denominator"]+=1;continue
        if p=="carrot":
            pid=r["plant_id"].strip()
            if missing(pid):out["invalid_plant"]+=1;continue
            carrot[g,pid].append(v)
        else:acc[g][0]+=v;acc[g][1]+=w
        out["admitted_endpoint_rows"]+=1
    if p=="carrot":
        by=defaultdict(list)
        for (g,_),vs in carrot.items():by[g].append(float(np.mean(vs)))
        ans={g:math.log1p(float(np.mean(v))) for g,v in by.items()}
    else:ans={g:v/(v+w) for g,(v,w) in acc.items() if v+w>0}
    out["endpoint_gardens"]=len(ans)
    return ans,dict(out)
def ridge(x,y,xt):
    mu=x.mean(0);sd=x.std(0);sd=np.where(sd>1e-12,sd,1.)
    a=(x-mu)/sd;b=(xt-mu)/sd
    ym=y.mean();ys=y.std()
    if ys<=1e-12:raise ValueError("CONSTANT_TRAIN_OUTCOME")
    yy=(y-ym)/ys
    coef=np.linalg.solve(a.T@a+4*np.eye(a.shape[1]),a.T@yy)
    return float(b@coef),ym,ys
def fit(data):
    by=defaultdict(list);sp={}
    for p,rows in data.items():
        g=sorted(rows);X=np.array([rows[k][0] for k in g]);y=np.array([rows[k][1] for k in g])
        vals=[]
        for i,k in enumerate(g):
            keep=np.arange(len(g))!=i
            a,ym,ys=ridge(X[keep,:6],y[keep],X[i,:6])
            b,_,_=ridge(X[keep],y[keep],X[i])
            obs=(y[i]-ym)/ys;v=[(obs-a)**2,(obs-b)**2];by[k].append(v);vals.append(v)
        v=np.array(vals);sp[p]={"gardens":len(g),"M0":float(v[:,0].mean()),"M1":float(v[:,1].mean()),"wins":int((v[:,0]>v[:,1]).sum())}
    x=np.array([np.mean(v,axis=0) for _,v in sorted(by.items())])
    delta=x[:,0]-x[:,1];n=len(x);rng=np.random.default_rng(20261210)
    ci=np.percentile(delta[rng.integers(n,size=(2000,n))].mean(1),[2.5,97.5])
    m0,m1=x.mean(0);wins=int((delta>0).sum())
    return {"status":"SUPPORTED_COMPOSITION_INCREMENT" if ci[0]>0 and wins/n>=.7 else "NO_SUPPORTED_COMPOSITION_INCREMENT","gardens":n,"M0":float(m0),"M1":float(m1),"delta":float(m0-m1),"relative_improvement":float((m0-m1)/m0),"positive_gardens":wins,"fixed_forecast_bootstrap_95pct":[float(v) for v in ci],"species":sp}
def test():
    x=np.arange(12,dtype=float).reshape(6,2);y=np.arange(6,dtype=float)
    a,_,_=ridge(x,y,x[0]);assert math.isfinite(a)
    assert flag("1") and not flag("0") and not flag("")
    print("ZGR02 synthetic tests PASS")
def main():
    test();o={"status":"SOURCE_STOP","effect_estimated":False,"raw_rows_redistributed":False}
    try:
        b=get(ZIP);assert hashlib.sha256(b).hexdigest()==SHA
        urban=ext("raw_data/explanatory_variables.txt","Urban_500")
        flora=ext("raw_data/plant_floristic_data.txt","SR_all_insect_pollinated_May_August")
        with zipfile.ZipFile(io.BytesIO(b)) as z:
            features,c=harvest(z);o["captures"]=c;data={};audit={}
            for p in P:
                y,a=response(z,p)
                d={}
                for g,v in y.items():
                    if (g,p) not in features or urban.get(g) is None or flora.get(g) is None:continue
                    h=features[g,p]
                    d[g]=(h[:4]+[urban[g],flora[g]]+h[4:],v)
                a["complete_gardens"]=len(d);audit[p]=a;data[p]=d
            o["endpoint_coverage"]=audit
            o["union_complete_gardens"]=len(set().union(*(set(d) for d in data.values())))
            if min(map(len,data.values()))<15 or o["union_complete_gardens"]<20:o["status"]="COVERAGE_STOP"
            else:o.update(fit(data),effect_estimated=True)
    except Exception as ex:o["error_type"]=type(ex).__name__;o["error_code"]=str(ex) if str(ex) in {"UNKNOWN_EXCLUSION_FLAG","CONSTANT_TRAIN_OUTCOME","ENV_KEY_STOP"} else "SOURCE_OR_MODEL_STOP"
    with open("zgr02_aggregate.json","w") as f:json.dump(o,f,sort_keys=True,indent=2)
    print("ZGR02_RESULT "+json.dumps(o,sort_keys=True),flush=True)
    if o["status"]=="SOURCE_STOP":raise SystemExit(1)
if __name__=="__main__":main()
