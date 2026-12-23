"""Study 980: how the live rules do on a way of reaching an AI that is absent from training (a hidden route).

    python -m mira.ask.routes980 pool979.npz reports/routes980.json
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
import json,sys,zlib
from collections import Counter,defaultdict
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from . import decide975 as d,decide978 as v,screen973 as q
from .decide979 import CUTS

def routes(D):return np.char.add(np.char.add(D["route"].astype("U60"),"|"),D["source"].astype("U5"))

def work(route):
    """Unlisted models are hidden from training too, half at a time."""
    D=d.D;m=D["model"];r=routes(D);X=D["X"];new=np.array([d.who(a) in ("older","other company") for a in m]);half=np.array([zlib.crc32(a.encode())%2 for a in m]);out=[]
    for h in (0,1):
        t=np.flatnonzero((r==route)&np.where(new,half==h,h==0));tr=(r!=route)&~(new&np.isin(m,m[t]));t=t[new[t]|np.isin(m[t],m[tr])]
        if not len(t):continue
        names,W,b,table=d.fit(X[tr],m[tr],D["effort"][tr]);F=v.within(X[tr],m[tr])
        for k in (1,3):
            for key,ix in d.groups(t,k):x=X[ix].mean(0);out.append((k,route,key[1],v.narrow(d.measure(names,x@W+b,table),{c:(n,x@w+a) for c,(n,w,a) in F.items()},v.GAPS[k])))
    return out

if __name__=="__main__":
    D=np.load(sys.argv[1]);r=routes(D);m=D["model"];real=~np.isin(m,["random-repeat","random-distinct"])
    use=[a for a in sorted(set(r[real&(D["source"]!="res")])) for w in [r==a] if w.sum()>=10 and any(((m==c)&~w).sum()>=10 for c in set(m[w]))]
    cuts=json.loads(CUTS.read_text());pc=lambda y:{a:round(100*u/sum(y.values()),1) for a,u in sorted(y.items())};out={}
    with ProcessPoolExecutor(4,initializer=d.init,initargs=(sys.argv[1],)) as p:R=[x for y in p.map(work,use) for x in y]
    for k in (1,3):
        B=[x for x in R if x[0]==k];N=Counter(x[1:3] for x in B);all_=defaultdict(Counter);firm=defaultdict(Counter);n=Counter(d.who(x[2]) for x in B)
        for x in B:
            a,l=d.answer(x[3],cuts[str(k)]["name"],cuts[str(k)]["company"]);a+="" if a in ("unknown","random") else " right" if d.right(a,l,x[2]) else " wrong";w=min(1/6,1/N[x[1:3]]);all_[d.who(x[2])][a]+=w
            if d.who(x[2])=="listed":firm[q.company(x[2])][a]+=w
        out[k]=dict(groups=dict(n),balanced_percent={a:pc(y) for a,y in all_.items()},by_company={a:pc(y) for a,y in sorted(firm.items())})
    json.dump(dict(hidden_routes=len(use),replies=out),open(sys.argv[2],"w"),indent=1);print(len(use),{k:a["balanced_percent"] for k,a in out.items()})
