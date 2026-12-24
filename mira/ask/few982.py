"""How many example lists from a new route repair the answers there (study 982).

    python -m mira.ask.few982 pool979.npz
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
import json,sys
import zlib
import numpy as np
from collections import defaultdict,Counter
from concurrent.futures import ProcessPoolExecutor
from . import decide975 as d,decide978 as v,screen973 as q,routes980 as r8
def job(a):
    rt,j,how=a;D=d.D;m=D["model"].copy();r=r8.routes(D);X=D["X"];ef=D["effort"];w=np.flatnonzero(r==rt);test=[];add=[]
    for c in sorted(set(m[w])):
        if c not in d.LISTED or ((m==c)&(r!=rt)).sum()<8:continue
        i=w[m[w]==c]
        if len(i)<17:continue
        i=np.random.default_rng(zlib.crc32((rt+c).encode())).permutation(i);add+=list(i[:j]);test+=list(i[8:])
    if not test:return []
    tr=np.flatnonzero(r!=rt);add=np.array(add,int)
    if how=="copies" and j:
        # new lists count as much as a third of the model's old ones
        extra=[]
        for c in set(m[add]):n=((m==c)&(r!=rt)).sum();k=add[m[add]==c];extra+=list(np.repeat(k,max(1,round(n/2/len(k)))))
        add=np.array(extra)
    ix_=np.r_[tr,add].astype(int);n,W,b,T=d.fit(X[ix_],m[ix_],ef[ix_]);F=v.within(X[ix_],m[ix_]);o=[]
    t=np.array(test)
    for k in(1,3):
        for c in sorted(set(m[t])):
            z=t[m[t]==c]
            for s in range(0,len(z)-k+1,k):x=X[z[s:s+k]].mean(0);o.append((j,how,k,rt,c,v.narrow(d.measure(n,x@W+b,T),{f:(a_,x@w_+b_) for f,(a_,w_,b_) in F.items()},v.GAPS[k])))
    return o
if __name__=="__main__":
    D=np.load(sys.argv[1]);r=r8.routes(D);C=json.loads(r8.CUTS.read_text());use=[a for a in sorted(set(r[D["source"]!="res"])) if (r==a).sum()>=17]
    J=[(a,j,h) for a in use for j,h in((0,"plain"),(1,"plain"),(2,"plain"),(4,"plain"),(8,"plain"),(1,"copies"),(2,"copies"),(4,"copies"),(8,"copies"))]
    with ProcessPoolExecutor(4,initializer=d.init,initargs=(sys.argv[1],)) as p:R=[x for y in p.map(job,J) for x in y]
    print(len({(x[3],x[4]) for x in R}),"model and route pairs")
    for k in(1,3):
        for j,h in sorted({(x[0],x[1]) for x in R}):
            B=[x for x in R if x[:3]==(j,h,k)];N=Counter(x[3:5] for x in B);c=Counter();f=defaultdict(Counter)
            for x in B:
                a,l=d.answer(x[5],C[str(k)]["name"],C[str(k)]["company"]);t="right" if a in("exact","short list") and d.right(a,l,x[4]) else "company" if a=="company" and d.right(a,l,x[4]) else a if a in("unknown","random") else "WRONG";w=1/N[x[3:5]];c[t]+=w;f[q.company(x[4])][t]+=w
            print(k,"replies,",j,"known",h,{a:round(100*u/sum(c.values()),1) for a,u in sorted(c.items())},{a:round(100*u["right"]/sum(u.values())) for a,u in sorted(f.items())})
