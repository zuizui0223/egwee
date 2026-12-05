#!/usr/bin/env python3
"""ECH02 source-only site-label reconciliation; no outcomes or site identities."""
from collections import Counter,defaultdict
import json,re
from audit_echinacea_author_semantics import official_drum,pinned,rows
from audit_echinacea_longterm_sources import HANDLES
from audit_ech02_focal_circle_join import HASHES,c

def components(m):
    adj=defaultdict(set);mapping=defaultdict(set);reverse=defaultdict(set)
    for r in m:
        a=("prefix",c(r["focalCd"]).split("-")[0]);b=("literal",c(r["site"]))
        adj[a].add(b);adj[b].add(a);mapping[b[1]].add(a[1]);reverse[a[1]].add(b[1])
    groups={};shapes=[];seen=set()
    for k in sorted(adj):
        if k in seen:continue
        todo=[k];seen.add(k);nodes=[]
        while todo:
            v=todo.pop();nodes.append(v)
            for u in adj[v]:
                if u not in seen:seen.add(u);todo.append(u)
        canonical=sorted(v[1] for v in nodes if v[0]=="prefix")
        literal=[v[1] for v in nodes if v[0]=="literal"]
        for x in canonical:groups[x]=canonical[0]
        shapes.append((len(canonical),len(literal)))
    return groups,{"literal_labels":len(mapping),"prefix_labels":len(reverse),
        "literal_one_to_many":sum(len(x)>1 for x in mapping.values()),
        "prefix_one_to_many":sum(len(x)>1 for x in reverse.values()),
        "connected_components":len(shapes),"component_shape_counts":{str(a)+"prefix_"+str(b)+"literal":n for (a,b),n in sorted(Counter(shapes).items())},
        "circle_counts_per_component_sorted":sorted(Counter(groups[c(r["focalCd"]).split("-")[0]] for r in m).values())}
def run():
    d={"status":"SITE_LABEL_AUDIT_PENDING","raw_labels_exported":False,"outcomes_read":False,"model_fitted":False}
    try:
        f=official_drum(HANDLES["ECH02"]);m=rows(pinned(f,"mating_potential.csv",HASHES["mating_potential.csv"]))
        code=pinned(f,"aster_analysis.R",HASHES["aster_analysis.R"]).decode("utf-8-sig")
        doc=pinned(f,"readme.txt",HASHES["readme.txt"]).decode("utf-8-sig")
        if len(m)!=1278:raise ValueError("source count")
        g,info=components(m);d.update(info)
        # Redact all quoted literals and do not output location fields or identifiers.
        lines=[]
        for i,l in enumerate(code.splitlines(),1):
            if re.search(r"\bsite\b|\$site|focalCd",l,re.I) and re.search(r"<-|\bifelse\b|case_when|recode|replace|sub\(|strsplit|filter\(|%in%|\bmerge\b|mutate\(",l):
                if re.search(r"latitude|longitude|coordinates?|\bGPS\b",l,re.I):continue
                z=re.sub(r'"[^"]*"|\'[^\']*\'',"<quoted>",l.strip())
                if len(z)<300:lines.append({"line":i,"redacted_code":z})
        d["author_site_code_structure"]=lines[:75]
        d["readme_site_methods_present"]=("Methods for processing data" in doc)
        d["status"]="SITE_LABEL_AUDIT_COMPLETE"
    except Exception as e:d.update(status="SITE_LABEL_AUDIT_STOP",reason=type(e).__name__)
    return d
if __name__=="__main__":print(json.dumps(run(),indent=2))
