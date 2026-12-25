import sys;sys.path[:0]=["data/atlas-gpu","."]
import numpy as np
from collections import Counter,defaultdict
from mira.unified import collect992 as c2,collect966 as c6,score991 as s1,net991 as n1
from mira.unified.collect969 import company
R=c2.rows("movie-responses.csv");i,x,ts=c2.read("app");M={}
for r in R:
    t=c6.tidy(r["answer_text"]);M[t]=r
N=dict(np.load(n1.COMPANY))["app"];E=s1.n7(dict(np.load(s1.COM))["app"]);P=N+E;top=P[:,:6].argmax(1)
rr=[M.get(t) for t in ts];print("matched",sum(r is not None for r in rr),len(ts))
def show(name,m):print(f"{name:34s} n={m.sum():4d}",dict(Counter(s1.NAME[a] for a in top[m]).most_common(4)),"net",dict(Counter(s1.NAME[a] for a in N[m][:,:6].argmax(1)).most_common(3)),"enc",dict(Counter(s1.NAME[a] for a in E[m][:,:6].argmax(1)).most_common(3)))
pl=np.array([r["platform"] if r else "" for r in rr]);cited=np.array([int(r["n_cited"] or 0) if r else -1 for r in rr]);tr=np.array([int(r["n_trace_steps"] or 0) if r else -1 for r in rr]);res=np.array([int(r["n_resources"] or 0) if r else -1 for r in rr]);L=np.array([len(t) for t in ts])
for p in sorted(set(pl)):
    m=pl==p;show(p,m);print("   resources",np.percentile(res[m],[0,25,50,75,100]),"steps",np.percentile(tr[m],[0,50,100]),"len",np.percentile(L[m],[10,50,90]))
    for n,q in (("no sources",res==0),("sources",res>0),("no steps",tr==0),("short half",L<=np.median(L[m])),("long half",L>np.median(L[m]))):
        if (m&q).sum():show("   "+n,m&q)
    # opening of replies, structure only
    f=lambda g:round(float(np.mean([g(t) for t,k in zip(ts,m) if k])),2)
    print("   paras",f(lambda t:t.count("\n\n")+1),"lines",f(lambda t:t.count("\n")+1),"colon-lines",f(lambda t:sum(l.rstrip().endswith(":") for l in t.split("\n"))),"emdash/1k",f(lambda t:1000*t.count("—")/len(t)),"semicolon/1k",f(lambda t:1000*t.count(";")/len(t)),"curly",f(lambda t:"’" in t),"digits/1k",f(lambda t:1000*sum(c.isdigit() for c in t)/len(t)),"first person",f(lambda t:" I " in t),"endswith ?",f(lambda t:t.rstrip().endswith("?")))
