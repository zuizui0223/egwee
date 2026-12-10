#!/usr/bin/env python3
"""SC01A supplement-only structured header inspection; no body count values."""
import hashlib,json,re,io,zipfile
from xml.etree import ElementTree as ET
from sc01a_independent_si_source import read,BASE,FILES,NS,text
from pathlib import Path
W=NS["w"]
def main():
    b=read(BASE+FILES[1])
    assert hashlib.sha256(b).hexdigest()=="a190d01567d9e34228f46ce40fb39c8b385cc17e3bed38c2f33f6ab0038c7bb1"
    with zipfile.ZipFile(io.BytesIO(b)) as z:r=ET.fromstring(z.read("word/document.xml"))
    tabs=[]
    for tab in r.findall(".//w:tbl",NS):
        out=[]
        for i,row in enumerate(tab.findall("w:tr",NS)):
            cells=[]
            for c in row.findall("w:tc",NS):
                v=text(c)
                sp=c.find("w:tcPr/w:gridSpan",NS);span=int(sp.attrib.get("{"+W+"}val","1")) if sp is not None else 1
                vm=c.find("w:tcPr/w:vMerge",NS)
                merge=vm.attrib.get("{"+W+"}val","continue") if vm is not None else None
                # Header rows and footer *labels* only. Body numeric entries suppressed.
                if i<3:
                    label=re.sub(r"\d+","N",v)[:120]
                else:
                    label="<EMPTY>" if not v else "<NUM>" if re.fullmatch(r"[-+]?\d+(?:[.,]\d+)?%?",v) else re.sub(r"\d+","N",v)[:60]
                cells.append({"span":span,"merge":merge,"kind":label})
            out.append({"row":i,"cells":cells})
        tabs.append(out)
    # Caption lines from paragraphs outside tables, no body effects.
    caps=[re.sub(r"\d+(?:[.,]\d+)?","N",text(p))[:500] for p in r.findall("w:body/w:p",NS) if text(p)]
    print(json.dumps({"status":"SC01A_LAYOUT_ONLY_COMPLETE","tables":tabs,"captions":caps[:12],"outcomes_computed":False},sort_keys=True),flush=True)
if __name__=="__main__":main()
