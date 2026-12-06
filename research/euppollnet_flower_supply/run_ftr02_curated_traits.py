#!/usr/bin/env python3
"""FTR02 same-source observation sensitivity with independently recorded flower lengths."""
import io,json,math,hashlib
from collections import Counter,defaultdict
import numpy as np
from openpyxl import load_workbook
from run_ftr01_trait_allocation import download, name, binomial, trait_table, harvest, auc, summarize
URL="https://media.springernature.com/original/springer-static/esm/art%3A10.1038%2Fs41598-024-64755-5/MediaObjects/41598_2024_64755_MOESM2_ESM.xlsx"
SHA="815e128a35a0dd3540f23c342e2759da5863fecc62ed8b3ca000512f913b0f64"
def curated():
    b=download(URL);assert hashlib.sha256(b).hexdigest()==SHA
    w=load_workbook(io.BytesIO(b),read_only=True,data_only=True)
    it=iter(w["corolla_tube_length"].values);assert tuple(next(it))==("species","corolla_tube_length(mm)")
    n=Counter();seen=Counter();t={}
    for s,v in it:
        n["rows"]+=1
        if not isinstance(s,str) or not binomial(name(s)):n["non_binomial"]+=1;continue
        s=name(s);seen[s]+=1
        try: x=float(v)
        except (TypeError,ValueError):n["non_numeric"]+=1;continue
        if not math.isfinite(x) or x<0:n["invalid"]+=1;continue
        if x==0:n["zero"]+=1;continue
        t[s]=x
    w.close();assert n["rows"]==388
    t={s:v for s,v in t.items() if seen[s]==1}
    n["duplicate_labels"]=sum(v>1 for v in seen.values());n["valid_positive_unique"]=len(t)
    return t,dict(n)
def rank(a):
    a=np.asarray(a);order=np.argsort(a,kind="stable");out=np.empty(len(a));i=0
    while i<len(a):
        j=i+1
        while j<len(a) and a[order[j]]==a[order[i]]:j+=1
        out[order[i:j]]=(i+j-1)/2+1;i=j
    return out
def compare(a,b,ps):
    ps=sorted(ps);o={"n":len(ps)}
    if len(ps)<10:return {**o,"status":"COVERAGE_STOP"}
    x=np.array([a[s] for s in ps]);y=np.array([b[s] for s in ps]);lr=np.log(x/y)
    def corr(u,v):return float(np.corrcoef(u,v)[0,1]) if min(np.std(u),np.std(v))>0 else None
    return {**o,"status":"SOURCE_AGREEMENT_DESCRIPTIVE","spearman":corr(rank(x),rank(y)),"pearson_log":corr(np.log(x),np.log(y)),"median_nhm_over_measured":float(np.exp(np.median(lr))),"median_absolute_log_ratio":float(np.median(abs(lr))),"median_absolute_mm":float(np.median(abs(x-y)))}
def get_rows(groups,families,tables):
    records=[[] for _ in tables];within=[[] for _ in tables];audit=Counter();fs=set();nf=0
    common=set.intersection(*(set(t) for t in tables))
    for k,raw in sorted(groups.items()):
        p=defaultdict(lambda:[0,0])
        for s,v in raw.items():
            q=name(s);p[q][0]+=v[0];p[q][1]+=v[1]
        denom=np.array(list(p.values())).sum(0);ps=sorted(set(p)&common)
        if len(ps)<3 or any(len({t[s] for s in ps})<2 for t in tables):audit["trait_support_stop"]+=1;continue
        a=np.array([p[s] for s in ps]);n=a.sum(0)
        if min(n)<10 or min(n/denom)<.5:audit["capture_coverage_stop"]+=1;continue
        for i,t in enumerate(tables):records[i].append((k,auc(a[:,0],a[:,1],[t[s] for s in ps]),ps))
        by=defaultdict(list)
        for s in ps:
            if s in families:by[families[s]].append(s)
        vals=[[] for _ in tables];sp=[]
        for f,ss in sorted(by.items()):
            if len(ss)<2 or any(len({t[s] for s in ss})<2 for t in tables):continue
            v=np.array([p[s] for s in ss]);n=v.sum(0)
            if min(n)<5:continue
            for i,t in enumerate(tables):vals[i].append(auc(v[:,0],v[:,1],[t[s] for s in ss]))
            sp+=ss;fs.add(f);nf+=1
        if sp:
            for i in range(len(tables)):within[i].append((k,float(np.mean(vals[i])),sp))
    return records,within,dict(audit),{"family_strata":nf,"families":len(fs)}
def paired(rs,seed):
    assert len(rs)==2 and len(rs[0])==len(rs[1])
    a,b=rs;diff=defaultdict(list)
    for (k,x,ps),(k2,y,ps2) in zip(a,b):
        assert k==k2 and ps==ps2
        diff[k[0]].append(x-y)
    if len(a)<20 or len(diff)<10 or len({s for _,_,p in a for s in p})<20:return {"status":"COVERAGE_STOP"}
    d=np.array([np.mean(v) for _,v in sorted(diff.items())]);r=np.random.default_rng(seed);ci=np.percentile(d[r.integers(len(d),size=(2000,len(d)))].mean(1),[2.5,97.5])
    return {"status":"PAIRED_DESCRIPTIVE","nhm_minus_liu":float(d.mean()),"paired_programme_95pct":[float(v) for v in ci]}
def main():
    assert np.allclose(rank([2,1,1,4]),[3,1.5,1.5,4])
    nhm,na,sha=trait_table();liu,la=curated();groups,families=harvest()
    plants={name(p) for v in groups.values() for p in v};assert len(plants)==806
    c=set(nhm)&set(liu)
    a,b,ex,f=get_rows(groups,families,[liu])
    aa,bb,ex2,f2=get_rows(groups,families,[nhm,liu])
    out={"status":"FTR02_COMPLETED","source_coverage":{"nhm":na,"liu":la,"source_labels":len(plants),"liu_matched":len(plants&set(liu)),"common_matched":len(plants&c)},"agreement_all":compare(nhm,liu,c),"agreement_observed":compare(nhm,liu,c&plants),
         "curated_only":{"exclusions":ex,"primary":summarize(a[0],20261213),"family":{**summarize(b[0],20261214),**f}},
         "common_frame":{"exclusions":ex2,"nhm_primary":summarize(aa[0],20261215),"liu_primary":summarize(aa[1],20261215),"paired_primary":paired(aa,20261215),"nhm_family":summarize(bb[0],20261216),"liu_family":summarize(bb[1],20261216),"paired_family":paired(bb,20261216),**f2},
         "raw_rows_redistributed":False,"independent_interaction_replication":False}
    with open("ftr02_aggregate.json","w") as f:json.dump(out,f,indent=2,sort_keys=True)
    print("FTR02_RESULT "+json.dumps(out,sort_keys=True),flush=True)
if __name__=="__main__":main()
