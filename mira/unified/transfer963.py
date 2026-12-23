"""Test A: frozen 962 systems on a second and third publisher."""
import json
from collections import Counter
import numpy as np
from . import train962 as t,roster962 as ro
from .train962 import K,FAM,ROOT,target,net
from .score962 import fuse,unknown,frozen,interval,REPORT as R962
from .collect963 import RAW
REPORT=ROOT/"reports/transfer963.json"

def bank(name):
    with np.load(RAW/(name+"963.npz"),allow_pickle=False) as a:return a["ids"],a["x"].astype(np.float32)

def measure(ids,x,y,z,ok,compare=True):
    kn=y<K;guess=z[:,:K].argmax(1);hit=kn&(guess==y);old=np.isin(y,[ro.KNOWN.index(m) for m in net.TARGETS])
    a,b=frozen(x[old]) if compare and old.any() else (np.array([]),)*2
    out=dict(known=int(kn.sum()),correct=int(hit.sum()),interval=interval(hit[kn].astype(float),ids[kn,2]) if kn.any() else None,
        family=int((FAM[guess]==FAM[y])[kn].sum()),kept=int((ok&kn).sum()),kept_correct=int((ok&hit).sum()),
        shared=int(old.sum()),shared_correct=int(hit[old].sum()),shared_954=int((a==y[old]).sum()) if len(a) else None,shared_960=int((b==y[old]).sum()) if len(b) else None)
    for role in sorted(set(ids[~kn,0])):
        m=~kn&(ids[:,0]==role);out["accepted_"+str(role)]=[int((ok&m).sum()),int(m.sum())]
    out["by"]={ro.KNOWN[j]:[int(hit[y==j].sum()),int((y==j).sum()),Counter(ro.KNOWN[i] for i in guess[y==j]).most_common(2)] for j in sorted(set(y[kn]))}
    return out

def main():
    mode,name,cut=json.loads(R962.read_text())["chosen"];models,mean,sd=t.models();res={}
    for key in ("bank","yale"):
        ids,x=bank(key);y=np.array([target(m) for m in ids[:,4]])
        if key=="bank":m=ids[:,1]!="v1";ids,x,y=ids[m],x[m],y[m]
        z=fuse(t.predict(models,x,mean,sd),mode);ok=unknown(z)[name]>=cut
        res[key]=measure(ids,x,y,z,ok)
        print(key,{k:v for k,v in res[key].items() if k!="by"})
        print({k:v[:2] for k,v in res[key]["by"].items()})
    REPORT.write_text(json.dumps(res,indent=1),encoding="utf-8",newline="\n")
if __name__=="__main__":main()
