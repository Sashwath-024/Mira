"""Study 988: the same amount of training text from one publisher or from two, scored on a third."""
import glob,json,re,sys
from collections import Counter
import numpy as np
from .perco987 import NAMES,bench,clean,deseret,take,usual,recall
from . import perco987 as pc

def econ(root,join=4):
    by={};seen=set()
    for p in sorted(glob.glob(root+"/results/*/runs.jsonl")):
        for l in open(p):
            if not l.strip():continue
            a=json.loads(l);t=a.get("reasoning_summary");m=(a.get("model_name") or "").lower()
            if isinstance(t,str) and len(t)>=100 and t not in seen:seen.add(t);by.setdefault(m,[]).append(t)
    out=[]
    for m,ts in sorted(by.items()):
        c=next((c for c in NAMES if c in m),"other")
        out+=[("econ",str(i),c,m,"\n".join(ts[i:i+join])) for i in range(0,len(ts)-join+1,join)]
    return out

def curly(rows):
    out={}
    for c in NAMES:
        t=[r[4] for r in rows if r[2]==c and re.search("['\u2019]",r[4])]
        if t:out[c]=[len(t),round(sum("\u2019" in x for x in t)/len(t),3)]
    return out

def fit_score(train,test,names):
    """Company classifier limited to the given companies."""
    old=pc.NAMES;pc.NAMES=names
    try:
        S=usual(train,[r[4] for r in test]);y=np.array([r[2] for r in test]);return recall(S,y,np.ones(len(y),bool))
    finally:pc.NAMES=old

def main(bs,de,ec):
    raw={"bench":bench(bs),"deseret":deseret(de),"econ":econ(ec)};out={"curly":{k:curly(v) for k,v in raw.items()}}
    P={k:[(*r[:4],clean(r[4],True)) for r in v if r[2]!="other"] for k,v in raw.items()}
    out["replies"]={k:dict(Counter(r[2] for r in v)) for k,v in P.items()}
    five=[c for c in NAMES if c!="gpt"]
    cap=min(sum(len(r[4]) for r in P[k] if r[2]==c) for k in P for c in five);out["characters per company"]=cap
    draw=lambda k,c,n,s:[("",k,c,"",t) for t in take([r for r in P[k] if r[2]==c],n,s)]
    out["runs"]={}
    for target,names in(("bench",five),("deseret",five),("econ",five),("deseret",NAMES)):
        a,b=[k for k in P if k!=target];test=[r for r in P[target] if r[2] in names]
        if len(test)>2500:
            r=np.random.default_rng(7);keep=[]
            for c in names:
                i=[j for j,x in enumerate(test) if x[2]==c];keep+=list(r.permutation(i)[:500])
            test=[test[i] for i in keep]
        res={}
        for s in range(5):
            for label,parts in((a,[(a,cap)]),(b,[(b,cap)]),("mix",[(a,cap//2),(b,cap//2)])):
                train=[r for k,n in parts for c in names for r in draw(k,c,n,s)]
                m,by,said=fit_score(train,test,names);res.setdefault(label,[]).append((m,by))
        out["runs"][target+(" with gpt" if len(names)==6 else "")]={k:{"mean":round(float(np.mean([x[0] for x in v])),3),"draws":[round(x[0],3) for x in v],"by":{c:round(float(np.mean([x[1][c] for x in v])),2) for c in v[0][1]}} for k,v in res.items()}
        print(target,len(names),{k:v["mean"] for k,v in out["runs"][target+(" with gpt" if len(names)==6 else "")].items()},file=sys.stderr,flush=True)
    return out

if __name__=="__main__":print(json.dumps(main(*sys.argv[1:4]),indent=1))
