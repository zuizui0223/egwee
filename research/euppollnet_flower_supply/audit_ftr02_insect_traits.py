#!/usr/bin/env python3
"""Source-level insect trait inventory; do not fit ecological effects."""
import io,json,hashlib,zipfile,re
from collections import Counter
from openpyxl import load_workbook
from run_ftr01_trait_allocation import download
URL="https://zenodo.org/records/18032357/files/pollinator_traits_bees_hoverflies_repository.zip?download=1"
def audit():
    b=download(URL);assert hashlib.md5(b).hexdigest()=="7a50cc03e2c5a287e663dc5d029f8026"
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        m=[n for n in z.namelist() if n.endswith("/traits_raw_bees_hoverflies.xlsx") or n=="traits_raw_bees_hoverflies.xlsx"]
        assert len(m)==1
        w=load_workbook(io.BytesIO(z.read(m[0])),read_only=True,data_only=True);s=w.active;it=iter(s.values)
        h=[list(next(it)) for _ in range(3)]
        columns=[]
        # Header may use merged cells: propagate top two hierarchy levels within row.
        filled=[row.copy() for row in h]
        for r in filled[:2]:
            for i in range(1,len(r)):
                if r[i] is None:r[i]=r[i-1]
        for i in range(len(h[0])):
            title=" | ".join(str(r[i]) for r in filled if r[i] is not None)
            if re.search(r"tongue|proboscis|inter.tegular|mouthpart|body length",title,re.I):columns.append((i,title))
        counts=Counter();nonmissing=Counter()
        for row in it:
            order=str(row[0]).strip().casefold();counts[order]+=1
            for i,title in columns:
                v=row[i]
                if v is not None and str(v).strip().casefold() not in ("","na","nan","none","not applicable"):nonmissing[(order,i)]+=1
        w.close()
        meta=[n for n in z.namelist() if n.endswith("/metadata_traits_raw.xlsx") or n=="metadata_traits_raw.xlsx"]
        notes=[]
        if len(meta)==1:
            w=load_workbook(io.BytesIO(z.read(meta[0])),read_only=True,data_only=True)
            for row in w.active.values:
                if any(re.search(r"tongue length|proboscis|mouthpart",str(v),re.I) for v in row if v is not None):
                    notes.append([str(v)[:400] if v is not None else None for v in row])
            w.close()
        return {"status":"SOURCE_INVENTORY_ONLY","sha256":hashlib.sha256(b).hexdigest(),"publisher_md5_verified":True,"orders":dict(counts),"columns":[{"column":i+1,"title":t,"nonmissing_by_order":{o:nonmissing[o,i] for o in counts}} for i,t in columns],"metadata_relevant_rows":notes,"model_admission":False}
if __name__=="__main__":
    try:o=audit()
    except Exception as e:o={"status":"SOURCE_STOP","error_type":type(e).__name__,"http_status":getattr(e,"code",None)}
    with open("ftr02_insect_inventory.json","w") as f:json.dump(o,f,indent=2)
    print("FTR02_INSECT "+json.dumps(o,sort_keys=True),flush=True)
