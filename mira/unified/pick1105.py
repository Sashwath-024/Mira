"""Study 1105: which fixed ordinary questions tell the listed versions apart best. Ranked on low thinking, checked on high.

    python -m mira.unified.pick1105 <bullshit-benchmark clone>
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
import json,sys,zlib
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from .fixed1103 import asked,load
from .lean989 import Reader

def job(a):
    """Score every reply with a reader that never saw its question."""
    root,f=a;R=load(root);ms=sorted({r[2] for r in R});y=np.array([ms.index(r[2]) for r in R]);g=np.array([zlib.crc32(("1105/"+r[0]).encode())%4 for r in R])==f
    r=Reader([x[4] for x,b in zip(R,~g) if b]);n=np.bincount(y[~g],minlength=len(ms));m=r.fit(y[~g],(~g).sum()/len(ms)/n[y[~g]])
    return np.flatnonzero(g),np.log(m.predict_proba(r.see([x[4] for x,b in zip(R,g) if b]))+1e-9)

def main(root):
    R=load(root);ms=sorted({r[2] for r in R});y=np.array([ms.index(r[2]) for r in R]);P=np.zeros((len(R),len(ms)))
    with ProcessPoolExecutor(4) as p:
        for i,z in p.map(job,[(root,f) for f in range(4)]):P[i]=z
    e=np.array([r[3] for r in R]);q=np.array([r[0] for r in R]);s=P[np.arange(len(R)),y];S=defaultdict(dict)
    for k in np.unique(q):
        for t in("low","high"):
            b=(q==k)&(e==t)
            if b.sum()>=.8*len(ms):S[t][k]=float(s[b].mean())
    both=[k for k in S["low"] if k in S["high"]];r=np.corrcoef([S["low"][k] for k in both],[S["high"][k] for k in both])[0,1]
    top=sorted(both,key=lambda k:-S["low"][k]);h=e=="high";out=dict(questions=len(both),low_high_correlation=round(float(r),2),best=top[:8],check={})
    for n,u in(("best 5 by low thinking",top[:5]),("all",both),("worst 5",top[-5:])):
        b=h&np.isin(q,u);v=[]
        for c in np.unique(y[b]):
            i=np.flatnonzero(b&(y==c))
            if len(i)>=5:v.append(P[i[:5]].mean(0).argmax()==c) if len(u)==5 else v.append(np.mean([P[np.random.default_rng(j).choice(i,5,replace=False)].mean(0).argmax()==c for j in range(100)]))
        out["check"][n]=dict(one=round(float((P[b].argmax(1)==y[b]).mean()),3),five=round(float(np.mean(v)),3))
    return out

if __name__=="__main__":
    r=main(sys.argv[1]);json.dump(r,open("reports/score1105.json","w"),indent=1);print(json.dumps(r,indent=1))
