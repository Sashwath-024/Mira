"""Study 977 lists: the 975 pool plus every reserved list that 975 and 976 have since used up.

    python -m mira.ask.pool977 dubias modeltrace archives archives2 chanshui pool977.npz      (raw lists, keep it out of git)
"""
import sys
import numpy as np
from . import extra975 as x,extra976 as y,pool975 as p,screen973 as q

SPLITS=np.linspace(-q.TOP,q.TOP,33);GAPS=[0,20,40,80,120,160,200,400];NEAR=[0,1,2,3,4,5,7,10,400]

def features(a):
    """973 features plus: opening numbers, signed steps, every second number, repeats, near-repeats and each half's favourites."""
    v=np.array(a);n=len(v);last={};again=[]
    for i,k in enumerate(a):
        if k in last:again.append(i-last[k])
        last[k]=i
    start=np.zeros(36);start[(v[0]-1)//10]=.5;b=(v-1)*8//q.TOP;skip=np.zeros((8,8));np.add.at(skip,(b[:-2],b[2:]),1);times=np.unique(v,return_counts=True)[1]
    return np.concatenate([q.features(a),start,q.share(np.bincount((v[:12]-1)*24//q.TOP,minlength=24)),q.share(np.histogram(np.diff(v),SPLITS)[0]),q.share(skip),
        q.share(np.histogram(again,GAPS)[0]),np.bincount(np.minimum(times,5),minlength=6)[1:]/n*3,
        q.share(np.histogram([np.abs(v[:i]-v[i]).min() for i in range(20,n)],NEAR)[0]),*[q.share(np.bincount((h-1)//5,minlength=71)) for h in (v[:n//2],v[n//2:])]])

def collect(dubias,trace,first,second,captures):
    rows=p.collect(dubias,trace);skip=x.seen(dubias);skip|={tuple(a) for v in x.modeltrace(trace,skip,"dev").values() for a in v}
    def add(source,d,row):
        for key,v in d.items():
            for i,a in enumerate(v):skip.add(tuple(a));rows.append((*row(key,i),source,a))
    add("mt2",x.modeltrace(trace,skip,"test"),lambda k,i:(k[0],k[2],"modeltrace",k[1]))
    add("ar",x.archives(first,skip),lambda k,i:(k[0],k[2],k[1],"?"))
    for name,d in y.load(dubias,second,captures,skip).items():
        s={"GPT at xhigh and max":"hx","DeepSeek and Grok captures":"cs","contributed models":"pr"}[name]
        add(s,d,lambda k,i:(k[0],f"chanshui-{i//3}" if s=="cs" else k[2],s+k[0],k[1]))
    return rows

if __name__=="__main__":
    rows=collect(*sys.argv[1:6]);X=np.array([features(r[-1]) for r in rows])
    np.savez(sys.argv[6],X=X,**{k:np.array([q.TWINS.get(r[i],r[i]) if k=="model" else r[i] for r in rows]) for i,k in enumerate(("model","env","route","effort","source"))})
    print(X.shape)
