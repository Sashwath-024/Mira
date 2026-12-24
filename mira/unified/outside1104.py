"""Study 1104: ways to say unknown for outside models, and two-name answers. See research/study1104.md."""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
import json,sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from .perco987 import NAMES,bench,deseret
from .places988 import econ
from .lean989 import Reader,STRAIGHT,choose
CAP=1000000

def outsiders(rows,cap):
    r=np.random.default_rng(1);by={}
    for i in r.permutation([i for i,x in enumerate(rows) if x[2]=="other"]):by.setdefault(rows[i][3],[]).append(rows[i])
    out=[];n=0
    while n<cap and any(by.values()):
        for m in sorted(by):
            if by[m] and n<cap:x=by[m].pop();out.append(x);n+=len(x[4])
    return out

def even(y,c):
    w=np.zeros(len(y))
    for a in c:w[y==a]=len(y)/len(c)/(y==a).sum()
    return w

def job(kind):
    B=bench(P[0]);tr=choose([r for r in B if r[0]=="train" and r[2]!="other"],CAP);y=[r[2] for r in tr]
    if kind!="six":o=outsiders([r for r in B if r[0]=="train"],CAP*(1 if kind=="seven" else 3));tr=tr+o;y=y+["other"]*len(o)
    if kind=="two":y=["other" if a=="other" else "listed" for a in y]
    y=np.array(y);c=sorted(set(y));R=Reader([STRAIGHT(r[4]) for r in tr]);m=R.fit(y,even(y,c));T={"choose":[r for r in B if r[0]=="choose"],"deseret":deseret(P[1]),"econ":econ(P[2])}
    return kind,list(m.classes_),{k:np.log(m.predict_proba(R.see([STRAIGHT(r[4]) for r in t]))+1e-9) for k,t in T.items()},{k:[r[2] for r in t] for k,t in T.items()}

def main():
    with ProcessPoolExecutor(3) as p:D={a[0]:a[1:] for a in p.map(job,("six","seven","two"))}
    Y={k:np.array(v) for k,v in D["six"][2].items()};S={};out={"replies":{k:[int((v!="other").sum()),int((v=="other").sum())] for k,v in Y.items()},"ways":{},"pairs":{}}
    z6=D["six"][1];oc=D["seven"][0].index("other");lc=D["two"][0].index("listed")
    for k in Y:
        s=np.sort(z6[k],1);a=s[:,-1];S[k]={"a top score":a,"b gap":np.exp(s[:,-1])-np.exp(s[:,-2]),"c outside class":-D["seven"][1][k][:,oc],"e listed or outside":D["two"][1][k][:,lc]}
    ref={n:np.sort(S["choose"][n]) for n in S["choose"]};rank=lambda n,x:np.searchsorted(ref[n],x)/len(ref[n])
    for k in Y:S[k]["d both"]=rank("a top score",S[k]["a top score"])+rank("c outside class",S[k]["c outside class"])
    G={k:np.array(D["six"][0])[z6[k].argsort(1)[:,::-1][:,:2]] for k in Y}
    comp=lambda v,m:float(np.mean([v[m&(Y_==c)].mean() for c in NAMES if (m&(Y_==c)).any()]))
    for n in sorted(S["choose"]):
        L=Y["choose"]!="other";cut=np.quantile(S["choose"][n][L],.2);out["ways"][n]={}
        for k in Y:
            Y_=Y[k];l=Y_!="other";q=S[k][n];ok=q>=cut;c7=np.quantile(q[l],.3)
            out["ways"][n][k]=dict(kept=round(float(ok[l].mean()),3),right=round(float((ok&(G[k][:,0]==Y_))[l].mean()),3),outside_named=round(float(ok[~l].mean()),3),outside_at_70=round(float((q[~l]>=c7).mean()),3))
        print(n,out["ways"][n])
    gc=np.quantile(S["choose"]["b gap"],.5)
    for k in Y:
        Y_=Y[k];l=Y_!="other";one=G[k][:,0]==Y_;two=one|(G[k][:,1]==Y_);close=S[k]["b gap"]<gc
        out["pairs"][k]=dict(first=round(comp(one,l),3),best_two=round(comp(two,l),3),close=round(float(close[l].mean()),3),right_with_pair_when_close=round(comp(np.where(close,two,one),l),3),outside_pair=round(float(close[~l].mean()),3),pairs={a:n for a,n in sorted(((a,int(sum("+".join(sorted(g))==a for g in G[k][l&close]))) for a in {"+".join(sorted(g)) for g in G[k][l&close]}),key=lambda x:-x[1])[:4]})
        print(k,out["pairs"][k])
    json.dump(out,open("reports/score1104.json","w"),indent=1)
P=sys.argv[1:4]
if __name__=="__main__":main()
