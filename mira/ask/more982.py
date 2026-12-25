"""Do five or eight replies beat three, on hidden routes and in known settings (study 982).

    python -m mira.ask.more982 pool979.npz
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
import json,sys
import zlib
import numpy as np
from collections import defaultdict,Counter
from concurrent.futures import ProcessPoolExecutor
from . import decide975 as d,decide978 as v,screen973 as q,routes980 as r8
K=(1,2,3,5,8)
def grp(t,k):
    D=d.D;g=defaultdict(list)
    for i in t:g[(str(D["source"][i]),str(D["model"][i]),"",str(D["route"][i]))].append(i)
    for key,z in sorted(g.items()):
        z=np.random.default_rng(zlib.crc32(repr(key).encode())).permutation(z)
        for j in range(0,len(z)-k+1,k):yield key,z[j:j+k]
def measure_all(tr,t,tag):
    D=d.D;m=D["model"];X=D["X"];n,W,b,T=d.fit(X[tr],m[tr],D["effort"][tr]);F=v.within(X[tr],m[tr]);o=[]
    for k in K:
        for key,ix in grp(t,k):x=X[ix].mean(0);o.append((tag,k,key[0]+"|"+key[3],key[1],v.narrow(d.measure(n,x@W+b,T),{c:(a,x@w+z) for c,(a,w,z) in F.items()},v.GAPS[min(k,3)])))
    return o
def job(a):
    kind,x,h=a;D=d.D;m=D["model"];un=np.array([d.who(a) in("older","other company") for a in m])
    if kind=="route":
        r=r8.routes(D);half=np.array([zlib.crc32(a.encode())%2 for a in m]);t=np.flatnonzero((r==x)&np.where(un,half==h,h==0));tr=(r!=x)&~(un&np.isin(m,m[t]));t=t[un[t]|np.isin(m[t],m[tr])]
    else:
        # lists split at random within a prompt setting, so that big groups exist; unlisted models hidden a quarter at a time
        rnd=np.random.default_rng(7).integers(0,4,len(m));away=un&np.array([q.fold(a if q.company(a) in q.OURS else q.company(a))==h for a in m]);t=np.flatnonzero(((rnd==x)|un)&(away|~un)&(D["source"]!="res"));tr=(rnd!=x)&~away
        if x!=h:t=t[~un[t]]
    return measure_all(tr,t,kind) if len(t) else []
if __name__=="__main__":
    D=np.load(sys.argv[1]);r=r8.routes(D);C=json.loads(r8.CUTS.read_text());use=[a for a in sorted(set(r[(D["source"]!="res")&~np.char.startswith(D["model"].astype(str),"random")])) if (r==a).sum()>=16]
    J=[("route",a,h) for a in use for h in(0,1)]+[("same",x,h) for x in range(4) for h in range(4) if x==h]
    with ProcessPoolExecutor(4,initializer=d.init,initargs=(sys.argv[1],)) as p:R=[x for y in p.map(job,J) for x in y]
    for tag in("route","same"):
        # only model and route pairs that have groups at every size, so sizes compare fairly
        S=[{x[2:4] for x in R if x[0]==tag and x[1]==k} for k in K];both=set.intersection(*S);print("##",tag,len(both),"pairs")
        for k in K:
            B=[x for x in R if x[0]==tag and x[1]==k and x[2:4] in both];N=Counter(x[2:4] for x in B);c=defaultdict(Counter);f=defaultdict(Counter)
            for x in B:
                a,l=d.answer(x[4],C[str(min(k,3))]["name"],C[str(min(k,3))]["company"]);g=d.who(x[3]);t="right" if a in("exact","short list") and d.right(a,l,x[3]) else "company" if a=="company" and d.right(a,l,x[3]) else a if a in("unknown","random") else "WRONG "+a;w=1/N[x[2:4]];c[g][t]+=w
                if a=="exact" and t=="right":c[g]["(exact)"]+=w
                if g=="listed":f[q.company(x[3])][t]+=w
            tot=lambda y:sum(u for a,u in y.items() if a!="(exact)");print(k,{g:{a:round(100*u/tot(y),1) for a,u in sorted(y.items())} for g,y in c.items()},"right by company",{a:round(100*u["right"]/sum(u.values())) for a,u in sorted(f.items())})
