#!/usr/bin/env python3
"""Inventory curated morphology sources; no ecological outcome associations."""
import io,json,hashlib,zipfile
from openpyxl import load_workbook
from run_ftr01_trait_allocation import download
def liu():
    b=download("https://media.springernature.com/original/springer-static/esm/art%3A10.1038%2Fs41598-024-64755-5/MediaObjects/41598_2024_64755_MOESM2_ESM.xlsx")
    w=load_workbook(io.BytesIO(b),read_only=True,data_only=True)
    out=[]
    for s in w:
        h=next(s.iter_rows(min_row=1,max_row=1,values_only=True))
        out.append({"sheet":s.title,"rows":s.max_row,"columns":s.max_column,"header":[str(v)[:120] if v is not None else None for v in h]})
    w.close()
    return {"sha256":hashlib.sha256(b).hexdigest(),"bytes":len(b),"sheets":out}
def flores():
    b=download("https://zenodo.org/records/6963646/files/Data.zip?download=1")
    assert hashlib.md5(b).hexdigest()=="7104cd572505ab1d12a5b33a16d6f0b2"
    with zipfile.ZipFile(io.BytesIO(b)) as z:return {"sha256":hashlib.sha256(b).hexdigest(),"bytes":len(b),"published_md5_verified":True,"members":[{"name":f.filename,"bytes":f.file_size} for f in z.infolist() if not f.is_dir()]}
if __name__=="__main__":
    out={}
    for n,f in [("liu2024",liu),("flores2022",flores)]:
        try:out[n]={"status":"ACQUIRED_SCHEMA_ONLY",**f()}
        except Exception as e:out[n]={"status":"SOURCE_STOP","error_type":type(e).__name__,"http_status":getattr(e,"code",None)}
    with open("ftr01_curated_inventory.json","w") as f:json.dump(out,f,indent=2)
    print("FTR01_CURATED "+json.dumps(out,sort_keys=True),flush=True)
