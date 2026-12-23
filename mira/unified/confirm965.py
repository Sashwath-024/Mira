"""Recheck the eight confirmation releases with rules whose fitting never saw a held release."""
import json,sys
import numpy as np
from collections import Counter
from . import score965 as s5,bank962,roster962 as ro
from .train962 import ROOT
def main():
    data=s5.sets();hold=Counter(str(m) for r,m in data["bench cal"][0][:,[0,4]] if r=="held");print("held rows in BullshitBench calibration",dict(hold))
    ids,keep,x=bank962.read("confirm");ix=np.flatnonzero(keep&(ids[:,3]=="whole"));text={}
    for p in bank962.OUT.glob("confirm_*.jsonl.gz"):text.update({r[2]:r[3] for r in bank962.load(p)})
    data["confirm"]=ids[ix],np.asarray(x[ix],np.float32),[text[a] for a in ids[ix,5]]
    out=dict(held_rows=hold)
    for name,tag,w,src in (("963 mix, clean rule","963",.5,("speech cal","bench cal","team cal")),("965","965",.65,("speech cal","bench cal","team cal","trace cal"))):
        H,E=s5.logits(data,tag);Z={k:s5.norm(w*E[k]+(1-w)*H[k]) for k in data};accept,rule,_=s5.rule(data,H,E,Z,src);ok=accept("confirm");m=data["confirm"][0][:,4]
        out[name]=dict(rule=rule,accepted=[int(ok.sum()),len(ok)],by={str(a):[int(ok[m==a].sum()),int((m==a).sum())] for a in sorted(set(m))});print(name,out[name])
    (ROOT/"reports/confirm965.json").write_text(json.dumps(out,indent=1),encoding="utf-8",newline="\n")
if __name__=="__main__":main()
