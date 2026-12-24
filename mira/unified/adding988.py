"""Study 988, exploratory: add a small second place to all of BullshitBench's training text."""
import json,sys
import numpy as np
from .perco987 import NAMES,bench,clean,deseret,usual,recall
from .places988 import econ

def main(bs,de,ec):
    f=lambda rows:[(*r[:4],clean(r[4],True)) for r in rows if r[2]!="other"]
    base=[r for r in f(bench(bs)) if r[0]=="train"];more=f(econ(ec));test=f(deseret(de))
    y=np.array([r[2] for r in test]);q=np.array([r[1] for r in test]);T=[r[4] for r in test];hit={};out={}
    for n,train in(("bench",base),("bench+econ",base+more)):
        S=usual(train,T);m,by,said=recall(S,y,np.ones(len(y),bool));hit[n]=np.array(NAMES)[S.argmax(1)]==y
        out[n]={"mean":round(m,3),"by":{k:round(v,3) for k,v in by.items()},"said":dict(said)}
    Q=np.unique(q);C=sorted(set(y));I=np.random.default_rng(1).integers(0,len(Q),(2000,len(Q)))
    def boot(h):
        a=np.array([[h[(q==k)&(y==c)].sum() for c in C] for k in Q]);b=np.array([[((q==k)&(y==c)).sum() for c in C] for k in Q])
        return (a[I].sum(1)/b[I].sum(1)).mean(1)
    out["gain 95%"]=np.quantile(boot(hit["bench+econ"])-boot(hit["bench"]),[.025,.5,.975]).round(3).tolist()
    return out

if __name__=="__main__":print(json.dumps(main(*sys.argv[1:4])))
