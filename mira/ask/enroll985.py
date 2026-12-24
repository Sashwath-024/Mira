"""Teach the live rules new example lists from a real app, weighted as study 982 found best.

    python -m mira.ask.enroll985 pool979.npz learn.txt out-pool.npz model.json    (raw lists, keep them out of git)

learn.txt holds "# model | app and setting" lines, each followed by that chat's lists, one per line. Lists meant for the
fair test (research/study981.md) must never be put here. With four or more lists for a model and app, they are repeated
until they weigh half as much as the model's older lists. With fewer they count once, because study 982 found that
weighting up one to three lists does harm.
"""
import sys
from collections import defaultdict
from pathlib import Path
import numpy as np
from . import decide975 as d,decide978 as v,screen973 as q
from .decide979 import CUTS
from .pool977 import features

def read(path):
    out=defaultdict(list);key=None
    for l in Path(path).read_text(encoding="utf-8").splitlines():
        if l.startswith("#"):
            key=tuple(a.strip() for a in l[1:].split("|",1));assert len(key)==2 and q.TWINS.get(key[0],key[0]) in d.LISTED,f"unknown model or no app: {l[:60]}"
        elif l.strip():
            a=q.numbers(v.tidy(l))[:300];assert key,"a list comes before its first # line"
            if len(a)>=165:out[key].append(a)
            else:print("too short, left out:",key,len(a))
    return out

def add(D,lists):
    """Append each app's lists, repeated by the study 982 rule."""
    rows={k:[] for k in D}
    for (m,app),v_ in lists.items():
        m=q.TWINS.get(m,m);old=int((D["model"]==m).sum());n=max(1,round(old/2/len(v_))) if len(v_)>=4 else 1;print(m,app,len(v_),"lists, each counted",n,"times")
        for a in v_:
            f=features(a)
            for _ in range(n):
                for k,x in dict(X=f,model=m,env=app,route=app,effort="?",source="app").items():rows[k].append(x)
    return {k:np.concatenate([D[k],np.array(rows[k],dtype=D[k].dtype if k=="X" else None)]) for k in D}

if __name__=="__main__":
    pool,learn,out,model=sys.argv[1:5];np.savez(out,**add(dict(np.load(pool)),read(learn)));v.MODEL=Path(model);v.build(out,CUTS)
