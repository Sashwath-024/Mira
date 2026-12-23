"""Accept or reject rules for unlisted models. Fitted on calibration rows only. See research/study964.md."""
import json,sys
import numpy as np
from . import bank962,roster962 as ro,score963 as s3,train962 as t,encoder963 as en
from .train962 import K,FAM,ROOT,target
from .score962 import fuse,retain
from .transfer963 import measure
REPORT=ROOT/"reports/reject964.json"
CALS=("speech cal","bench cal","team cal")

def norm(z):return z-np.logaddexp.reduce(z,1,keepdims=True)

def shape(texts):
    n=np.array([max(1,len(a)) for a in texts]);code=np.array([sum(c in "{}[]()<>=;_`\\$|#*/" for c in a) for a in texts])/n
    return np.c_[np.log(n)-7,code*10]

def summary(h,e,texts):
    """Score summaries of the hashed network (h), encoder (e) and their mix."""
    out=[]
    for z in (h,e,norm(.5*h+.5*e)):
        k=norm(z[:,:K]);p=np.exp(k);top=np.sort(k,1)
        fam=np.stack([p[:,FAM[:K]==f].sum(1) for f in range(len(ro.FAMILIES))],1)
        out+=[z[:,K],np.logaddexp.reduce(z[:,:K],1),top[:,-1],top[:,-1]-top[:,-2],-(p*k).sum(1),fam.max(1)]
    a,b=np.exp(norm(h[:,:K])),np.exp(norm(e[:,:K]));m=(a+b)/2+1e-12
    out+=[(h[:,:K].argmax(1)==e[:,:K].argmax(1)).astype(float),.5*(a*np.log((a+1e-12)/m)+b*np.log((b+1e-12)/m)).sum(1)]
    return np.c_[np.clip(np.stack(out,1),-20,20),shape(texts)]

def weights(source,release):
    """Equal weight per source, then per release within it."""
    w=np.zeros(len(source))
    for s in set(source):
        rs=sorted(set(release[source==s]))
        for a in rs:
            m=(source==s)&(release==a);w[m]=1/len(set(source))/len(rs)/m.sum()
    return w

def detector(kind):
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    from sklearn.linear_model import LogisticRegression
    from sklearn.ensemble import HistGradientBoostingClassifier
    if kind=="logistic":return make_pipeline(StandardScaler(),LogisticRegression(C=.1,max_iter=2000))
    return HistGradientBoostingClassifier(max_iter=120,learning_rate=.05,max_leaf_nodes=8,min_samples_leaf=60,l2_regularization=5,random_state=964)

def fit(kind,x,y,w):
    d=detector(kind);w=w*len(w);d.fit(x,y,**({"logisticregression__sample_weight":w} if kind=="logistic" else {"sample_weight":w}));return d

def score(d,x):
    p=np.clip(d.predict_proba(x)[:,1],1e-6,1-1e-6);return np.log(p/(1-p))

def line(cov,s,w,rate=.1):
    """Linear quantile of known scores given length and symbol share, by linear programming."""
    from sklearn.linear_model import QuantileRegressor
    ix=np.random.default_rng(964).permutation(len(s))[:2500]
    q=QuantileRegressor(quantile=rate,alpha=0,solver="highs").fit(cov[ix],s[ix],sample_weight=w[ix]*len(w))
    return q

def main():
    data=s3.sets()
    with np.load(s3.CACHE) as a:E={k:norm(a[k].astype(float)) for k in data}
    m,mean,sd=t.models(s3.ex.RUN/"model963.npz")
    H={k:fuse(t.predict(m,v[1],mean,sd),"network") for k,v in data.items()}
    Z={k:norm(.5*H[k]+.5*E[k]) for k in data};Y={k:np.array([target(a) for a in v[0][:,4]]) for k,v in data.items()}
    X={k:summary(H[k],E[k],v[2]) for k,v in data.items()};C={k:shape(v[2]) for k,v in data.items()}
    rows=[]
    for k in (*CALS,"speech cal none"):
        i=data[k][0]
        for j in range(len(i)):
            kn=Y[k][j]<K
            if kn or k!="team cal":rows.append((k,j,kn,k.split()[0],i[j,4],i[j,2]))
    src=np.array([a[3] for a in rows]);rel=np.array([a[4] for a in rows]);kn=np.array([a[2] for a in rows]);qu=np.array([a[5] for a in rows])
    x=np.stack([X[k][j] for k,j,*_ in rows]);cov=np.stack([C[k][j] for k,j,*_ in rows]);base=np.array([-Z[k][j,K] for k,j,*_ in rows])
    w=np.zeros(len(rows));w[kn]=weights(src[kn],rel[kn]);w[~kn]=weights(src[~kn],rel[~kn])
    fold=np.zeros(len(rows),int);rng=np.random.default_rng(964)
    short=np.array([a.split("_")[-1] for a in rel])
    for g,mask in ((qu,kn),(short,~kn)):
        u=sorted(set(g[mask]));f=dict(zip(u,rng.permutation(len(u))%5));fold[mask]=[f[a] for a in g[mask]]
    oof={"963 rule":base}
    for kind in ("logistic","trees"):
        o=np.zeros(len(rows))
        for f in range(5):o[fold==f]=score(fit(kind,x[fold!=f],kn[fold!=f],w[fold!=f]),x[fold==f])
        oof[kind]=o
    table={};cuts={}
    for kind,o in oof.items():
        for how in ("one cut","varying cut"):
            res=o
            if how=="varying cut":
                q=line(cov[kn],o[kn],w[kn]);res=o-q.predict(cov);cuts[kind]=[float(q.intercept_),*map(float,q.coef_)]
            cut=retain([res[kn&(src==s)] for s in ("speech","bench","team")])
            ok=res>=cut
            table[kind+", "+how]=dict(cut=cut,known={s:float(ok[kn&(src==s)].mean()) for s in ("speech","bench","team")},
                outside={s:float((ok*w)[~kn&(src==s)].sum()/w[~kn&(src==s)].sum()) for s in ("speech","bench")})
            print(kind,how,json.dumps(table[kind+", "+how]))
    best=min(table,key=lambda a:np.mean(list(table[a]["outside"].values())));print("chosen",best)
    full={k:fit(k,x,kn,w) for k in ("logistic","trees")}
    def accept(name,z,xx,cc):
        kind,how=name.split(", ");o=-z[:,K] if kind=="963 rule" else score(full[kind],xx)
        if how=="varying cut":o=o-cuts[kind][0]-cc@np.array(cuts[kind][1:])
        return o>=table[name]["cut"]
    out=dict(calibration=table,lines=cuts,chosen=best,tests={})
    for name in dict.fromkeys(("963 rule, one cut",best)):
        out["tests"][name]={}
        for k in data:
            if "cal" in k:continue
            i,xx,_=data[k];d=measure(i,xx,Y[k],Z[k],accept(name,Z[k],X[k],C[k]),compare=False);d.pop("by");out["tests"][name][k]=d
            print(name,"|",k,{a:b for a,b in d.items() if a in ("known","correct","kept","kept_correct") and d["known"] or a.startswith("accepted")})
    if "--confirm" in sys.argv:
        assert json.loads(REPORT.read_text(encoding="utf-8"))["chosen"]==best,"rule changed since lock"
        ids,keep,cx=bank962.read("confirm");ix=np.flatnonzero(keep&(ids[:,3]=="whole"));i=ids[ix]
        text={}
        for p in bank962.OUT.glob("confirm_*.jsonl.gz"):text.update({r[2]:r[3] for r in bank962.load(p)})
        ts=[text[a] for a in i[:,5]];cx=np.asarray(cx[ix],np.float32)
        h=fuse(t.predict(m,cx,mean,sd),"network");e=norm(en.predict(ts,en.trained()).astype(float));z=norm(.5*h+.5*e)
        out["confirm"]={}
        for name in dict.fromkeys(("963 rule, one cut",best)):
            ok=accept(name,z,summary(h,e,ts),shape(ts))
            out["confirm"][name]=dict(accepted=[int(ok.sum()),len(ok)],by={str(a):[int(ok[i[:,4]==a].sum()),int((i[:,4]==a).sum())] for a in sorted(set(i[:,4]))})
            print("CONFIRM",name,out["confirm"][name])
    REPORT.write_text(json.dumps(out,indent=1),encoding="utf-8",newline="\n")
if __name__=="__main__":main()
