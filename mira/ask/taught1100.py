"""Study 1100: live rules against rules taught Kimi K3.1 Pro from a real app.

    python -m mira.ask.taught1100 old-pool.npz new-pool.npz old-model.json new-model.json test.txt others.txt out.json
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
import json,sys
from collections import Counter,defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from . import decide975 as d,decide977 as t,decide978 as v,screen973 as q
from .decide979 import CUTS

def practice(path):
    """Study 978's cross-validation at the live cut-offs, every list group weighted as when the cut-offs were chosen."""
    with ProcessPoolExecutor(4,initializer=d.init,initargs=(path,)) as p:R=[r for x in p.map(v.work,[(s,e,g) for s in t.OLD+t.NEW if s!="res" for e in range(6) for g in range(4)]) for r in x]
    cuts=json.loads(CUTS.read_text());out={}
    for k in (1,2,3):
        B=[r for r in R if r[0]==k];n=Counter(r[1:3] for r in B);tot=Counter();r_=defaultdict(Counter)
        for _,s,m,_,x in B:
            w=min(1/8,1/n[s,m]);a,l=d.answer(x,**cuts[str(k)]);who=d.who(m);groups=[who]+([m] if m.startswith("kimi") else [])+(["outside"] if who in("older","other company") else [])
            for g in groups:
                tot[g]+=w;r_[g][a if a in("unknown","random") else a+(" right" if d.right(a,l,m) else " wrong")]+=w
                if a in("exact","short list") and "kimi-k3.1-pro" in l and m!="kimi-k3.1-pro":r_[g]["called K3.1 Pro"]+=w
        out[k]={g:{a:round(100*x/tot[g],2) for a,x in sorted(c.items())} for g,c in r_.items()}
    return out

def name(model,texts):v.MODEL=Path(model);a,l,m=v.name(texts);return dict(answer=a,names=l,name=round(m["name"],2),company=[m["first"],round(m["company"],2)],close=m["close"][:4])

def read(path):
    out=[];key=None
    for l in Path(path).read_text().splitlines():
        if l.startswith("#"):key=l[1:].split("|")[0].strip()
        elif l.strip():out.append((key,l))
    return out

if __name__=="__main__":
    old,new,mo,mn,test,others,out=sys.argv[1:8];T=[l for _,l in read(test)]
    r=dict(test={n:{**{f"list {i+1}":name(m,[l]) for i,l in enumerate(T)},"together":name(m,T)} for n,m in(("live",mo),("taught",mn))},
        others=[dict(model=k,live=name(mo,[l]),taught=name(mn,[l])) for k,l in read(others)],practice=dict(live=practice(old),taught=practice(new)))
    Path(out).write_text(json.dumps(r,indent=1)+"\n")
