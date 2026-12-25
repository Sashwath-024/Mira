"""Study 989: quote marks as a false clue, and extra Kimi rows from one publisher."""
import json,re,sys
import numpy as np
from collections import Counter
from scipy.sparse import hstack
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from .perco987 import MASK,NAMES,bench,clean,deseret
from .places988 import econ

CAP=1500000
STRAIGHT=lambda t:clean(t,True)
def published(t):
    """The same cleaning with quotes left alone."""
    hold={"\u2018":"\ue000","\u2019":"\ue001","\u201c":"\ue002","\u201d":"\ue003"}
    t=clean(t.translate(str.maketrans(hold)),True)
    return t.translate(str.maketrans({v:k for k,v in hold.items()}))
def curl(t):
    t=re.sub(r"(^|[\s(\[])'",lambda m:m[1]+"\u2018",t).replace("'","\u2019")
    return re.sub(r'(^|[\s(\[])"',lambda m:m[1]+"\u201c",t).replace('"',"\u201d")
FLAT=str.maketrans({"\u2018":"'","\u2019":"'","\u201c":'"',"\u201d":'"'})

def choose(rows,cap,seed=0):
    r=np.random.default_rng(seed);out=[]
    for c in NAMES:
        by={}
        for i in r.permutation([i for i,x in enumerate(rows) if x[2]==c]):by.setdefault(rows[i][3],[]).append(rows[i])
        n=0
        while n<cap and any(by.values()):
            for m in sorted(by):
                if by[m] and n<cap:x=by[m].pop();out.append(x);n+=len(x[4])
    return out

class Reader:
    def __init__(self,texts):
        self.v=[TfidfVectorizer(analyzer="char",ngram_range=(2,4),sublinear_tf=True,min_df=5,max_features=150000,dtype=np.float32),
                TfidfVectorizer(ngram_range=(1,2),token_pattern=r"\w+|[^\w\s]",sublinear_tf=True,min_df=3,max_features=100000,dtype=np.float32)]
        self.X=hstack([v.fit_transform(texts) for v in self.v]).tocsr()
    def see(self,texts):return hstack([v.transform(texts) for v in self.v]).tocsr()
    def fit(self,y,w):
        self.m=LogisticRegression(C=10,max_iter=150).fit(self.X[w>0],y[w>0],sample_weight=w[w>0]);return self.m

def weights(y,extra,share=None):
    """Every company sums to the same total; extra rows take the given share of theirs."""
    w=np.ones(len(y))
    for c in NAMES:
        a=(y==c)&~extra;b=(y==c)&extra
        if share is not None and b.any():w[b]=share/b.sum();w[a]=(1-share)/a.sum()
        w[y==c]*=len(y)/len(NAMES)/w[y==c].sum()
    return w

def measure(p,y):
    by={c:round(float((p[y==c]==c).mean()),3) for c in NAMES if (y==c).any()};o=y!="kimi"
    return {"mean":round(float(np.mean(list(by.values()))),3),"called kimi":round(float(np.mean([(p[y==c]=="kimi").mean() for c in by if c!="kimi"])),3),"by":by}

def gap(f,p0,p1,y,q,n=2000):
    """Bootstrap over questions of a difference in a company-averaged rate."""
    Q=np.unique(q);C=[c for c in NAMES if (y==c).any() and (f!="lean" or c!="kimi")];ok=lambda p:p=="kimi" if f=="lean" else p==y
    I=np.random.default_rng(1).integers(0,len(Q),(n,len(Q)))
    b=np.array([[((q==k)&(y==c)).sum() for c in C] for k in Q])
    r=[(np.array([[ok(p)[(q==k)&(y==c)].sum() for c in C] for k in Q])[I].sum(1)/np.maximum(b[I].sum(1),1)).mean(1) for p in(p0,p1)]
    return np.quantile(r[1]-r[0],[.025,.5,.975]).round(3).tolist()

def main(bs,de,ec):
    B=bench(bs);base=choose([r for r in B if r[0]=="train" and r[2]!="other"],CAP);T={"deseret":[r for r in deseret(de) if r[2]!="other"],"bench":[r for r in B if r[0]=="test" and r[2]!="other"],"econ":[r for r in econ(ec) if r[2]!="other"]}
    Y={k:np.array([r[2] for r in v]) for k,v in T.items()};Q={k:np.array([r[1] for r in v]) for k,v in T.items()}
    yb=np.array([r[2] for r in base]);out={"training replies":dict(Counter(yb.tolist())),"quotes":{},"extra kimi":{}};P={}
    log=lambda *a:print(*a,file=sys.stderr,flush=True)
    for n,f in(("published",published),("straight",STRAIGHT)):
        R=Reader([f(r[4]) for r in base]);m=R.fit(yb,weights(yb,np.zeros(len(yb),bool)))
        for k in("deseret","bench"):
            t=[f(r[4]) for r in T[k]];views={"as published":t}
            if n=="published":views|={"all curly":[curl(x) for x in t],"all straight":[x.translate(FLAT) for x in t]}
            for a,x in views.items():
                p=m.predict(R.see(x));P[n,k,a]=p;out["quotes"][f"{n} | {k} | {a}"]=measure(p,Y[k]);log(n,k,a,out["quotes"][f"{n} | {k} | {a}"])
    for k in("deseret","bench"):out["quotes"][k+" straight minus published 95%"]=gap("right",P["published",k,"as published"],P["straight",k,"as published"],Y[k],Q[k])
    for source,targets in(("econ",["deseret"]),("deseret",["bench","econ"])):
        rows=base+T[source];y=np.array([r[2] for r in rows]);ex=np.arange(len(rows))>=len(base);K=y=="kimi"
        R=Reader([STRAIGHT(r[4]) for r in rows]);X={k:R.see([STRAIGHT(r[4]) for r in T[k]]) for k in targets};first={}
        for name,share in(("0%",0),("5%",.05),("natural",None),("50%",.5),("90%",.9),("all companies",None)):
            w=weights(y,ex,share) if name=="all companies" else None
            if w is None:
                use=~ex|K;w=np.zeros(len(y));w[use]=weights(y[use],ex[use],share)
            m=R.fit(y,w)
            for k in targets:
                p=m.predict(X[k]);first.setdefault(k,p);d=measure(p,Y[k]);d["lean over 0% 95%"]=gap("lean",first[k],p,Y[k],Q[k])
                out["extra kimi"][f"{source} -> {k} | {name}"]=d;log(source,k,name,d)
        out["extra kimi"][source+" natural share"]=round(float((ex&K).sum()/K.sum()),3)
    return out

if __name__=="__main__":print(json.dumps(main(*sys.argv[1:4]),indent=1))
