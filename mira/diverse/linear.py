"""Per-task conditional attribution. No phantom negatives for absent families."""
import sys,re,gc,time
from collections import Counter,defaultdict
import numpy as np
from scipy.special import softmax,logsumexp
from scipy.optimize import minimize
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.preprocessing import normalize
from threadpoolctl import threadpool_limits
from mira.single.models import shape
from .data import ROOT,REPORT,rows,ensure,digest,save,file,direct

DIM=65536


def folder(name):
    ensure(re.fullmatch(r"diverse-[0-9]+",name),"run")
    path=direct(ROOT/"runs"/name)
    ensure(file(path/"start.json")["data"]==digest(REPORT),"inputs")
    return path


def vectorizer(kind):
    opts=dict(lowercase=False,n_features=DIM,alternate_sign=False,norm=None,dtype=np.float32)
    if kind=="word":
        return HashingVectorizer(analyzer="word",token_pattern=r"(?u)\w+|[^\w\s]",ngram_range=(1,2),**opts)
    return HashingVectorizer(analyzer="char",ngram_range=(1,5),**opts)


def design(tr):
    # Each task has a fixed model grid after dropping incomplete training blocks.
    keys=[(r[1],r[2],r[5],r[6]) for r in tr]
    counts=Counter(keys)
    children=defaultdict(set)
    for k in counts:
        for i in range(4):
            children[k[:i]].add(k[i])
    factors={k:12000/counts[k]/np.prod([len(children[k[:i]]) for i in range(4)]) for k in counts}
    weights=np.array([factors[k] for k in keys])
    mask=np.array([[i in children[k[:2]] for i in range(5)] for k in keys])
    ensure(np.isclose(weights.sum(),12000) and (mask.sum(1)>=2).all(),"mass")
    return np.array([k[2] for k in keys]),weights,mask


def loss(logits,y,weights,mask):
    z=np.where(mask,logits,-np.inf)
    i=np.arange(len(y))
    value=weights@(logsumexp(z,axis=1)-z[i,y])
    grad=softmax(z,axis=1)
    grad[i,y]-=1
    return value,grad*weights[:,None]


def solve(blocks,dim,tr):
    y,weights,mask=design(tr)
    def objective(flat):
        w=flat.reshape(dim,5).astype(np.float32)
        z=np.vstack([x@w for x in blocks]).astype(float)
        val,g=loss(z,y,weights,mask)
        g=g.astype(np.float32)
        grad=np.zeros_like(w)
        start=0
        for x in blocks:
            end=start+x.shape[0]
            grad+=x.T@g[start:end]
            start=end
        return val+.5*(flat@flat),grad.ravel().astype(float)+flat
    res=minimize(objective,np.zeros(dim*5),method="L-BFGS-B",jac=True,options=dict(maxiter=160,ftol=1e-7,maxcor=5))
    ensure(np.isfinite(res.fun) and (res.success or res.nit==160),"optimizer")
    return res.x.reshape(dim,5),dict(iterations=int(res.nit),converged=bool(res.success),objective=float(res.fun))


def featurize(kind,tr):
    out={}
    if kind=="shape":
        z=np.asarray([shape(r[7]) for r in tr])
        out["mu"]=z.mean(0)
        out["sd"]=np.maximum(z.std(0),1e-6)
        blocks=[np.clip((z-out["mu"])/out["sd"],-10,10).astype(np.float32)]
    else:
        vec=vectorizer(kind)
        blocks=[]
        freq=np.zeros(DIM)
        for start in range(0,len(tr),1000):
            x=vec.transform(r[7] for r in tr[start:start+1000])
            freq+=np.bincount(x.indices,minlength=DIM)
            blocks.append(x)
        out["idf"]=(np.log((1+len(tr))/(1+freq))+1).astype(np.float32)
        for x in blocks:
            scale(x,out["idf"])
    print(kind,"fit",len(tr),flush=True)
    out["w"],info=solve(blocks,blocks[0].shape[1],tr)
    return out,info


def scale(x,idf):
    x.data=(np.log(x.data)+1)*idf[x.indices]
    return normalize(x,copy=False)


def apply(kind,p,ts):
    if kind=="shape":
        x=np.clip((np.asarray([shape(t) for t in ts])-p["mu"])/p["sd"],-10,10).astype(np.float32)
    else:
        x=scale(vectorizer(kind).transform(ts),p["idf"])
    return (x@p["w"].astype(np.float32)).astype(float)


def main(run):
    start=time.monotonic()
    tr=[r[:8] for r in rows() if r[0]=="train"]
    paired=[r for r in tr if r[1] in ("maa","alpaca")]
    for kind in ("mixed","word","complete","shape"):
        dst=run/(kind+".npz")
        if dst.exists():
            ensure(digest(dst)==file(run/(kind+".json"))["sha"],"receipt")
            continue
        p,info=featurize(kind,paired if kind in ("complete","shape") else tr)
        np.savez_compressed(dst,**p)
        save(run/(kind+".json"),dict(sha=digest(dst),**info))
        print(kind,info,round(time.monotonic()-start,1),flush=True)
        gc.collect()


if __name__=="__main__":
    with threadpool_limits(limits=1):
        main(folder(sys.argv[1]))
