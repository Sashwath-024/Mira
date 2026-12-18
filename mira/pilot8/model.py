"""Train the text classifier and candidate verifier. Inference uses arrays only."""
import json,hashlib
import numpy as np
from sklearn.feature_extraction.text import HashingVectorizer,TfidfTransformer
from sklearn.preprocessing import StandardScaler,normalize
from sklearn.linear_model import LogisticRegression
from mira.pilot7.frozen import Frozen
from .audit import INDEX,QUALITY,IDENTITY
from .collect import (ROOT,PHASES,GRID,batch,file,ensure,digest,unknowns,valid,chat,key,CAP)
from .features import compare,bytegrams

VEC=HashingVectorizer(analyzer=bytegrams,alternate_sign=False,n_features=32768,norm=None)
VARIANTS=("full","no_exact","shape","single")
BUDGETS=(1,2,4,8)


def verified_index():
    h=file(INDEX)
    ensure(hashlib.sha256(json.dumps(h,sort_keys=True).encode()).hexdigest()==file(QUALITY)["sha256"],"index drift")
    return h


def read(h,r,m,p):
    path=batch(r,m,p)
    ensure(digest(path)==h[path.name],"changed response file")
    rows=file(path)["rows"]
    return [IDENTITY.sub("[redacted]",v["text"]) if valid(v,chat(p,k),key(p,k,r),.7,CAP) else ""
            for k,v in enumerate(rows)]


def library(h,p):
    return np.array([[read(h,r,m,p) for r in range(2)] for m in range(10)],dtype=object)


def load(phase):
    h=verified_index()
    ids=list(range(10))
    if phase=="assess":
        ids+=unknowns()
    panels=PHASES[phase]
    refs=np.stack([library(h,p) for p in panels])
    q=np.array([[read(h,2,m,p) for m in ids] for p in panels],dtype=object)
    return panels,refs,q


def features(panels,refs,q):
    parts=[]
    for p,bank,qs in zip(panels,refs,q,strict=True):
        for k,task in enumerate(GRID[p]):
            a=compare(bank[:,:,k],qs[:,k],task)
            first=compare(bank[:,:1,k],qs[:,k],task)
            a.update(single=first["full"],single_ok=first["ok"])
            parts.append(a)
    return {name:np.stack([a[name] for a in parts]).reshape(len(panels),8,*parts[0][name].shape).swapaxes(1,2)
            for name in parts[0]}


def fit(data):
    panels,refs,q=data
    ensure(panels==PHASES["dev"] and q.shape==(16,10,8),"development only")
    texts=np.concatenate([refs.reshape(16,10,16),q],axis=2)
    truth=np.broadcast_to(np.arange(10)[None,:,None],texts.shape)
    ok=texts!=""
    x=VEC.transform(texts[ok])
    tf=TfidfTransformer().fit(x)
    clf=LogisticRegression(alpha=1.,max_iter=600).fit(tf.transform(x),truth[ok])
    ensure(clf.n_iter_.max()<600,"text convergence")
    model=dict(idf=tf.idf_,coef=clf.coef_,bias=clf.intercept_)
    a=features(*data)
    for name in VARIANTS:
        keep=a["single_ok" if name=="single" else "ok"]
        x=a[name][keep]
        y=np.broadcast_to(np.eye(10,dtype=bool)[None,:,None,:],keep.shape)[keep]
        scale=StandardScaler().fit(x)
        solver=LogisticRegression(alpha=1.,class_weight="balanced",max_iter=800).fit(scale.transform(x),y)
        ensure(solver.n_iter_.max()<800,"verifier convergence")
        model[name+"_mean"]=scale.mean_
        model[name+"_scale"]=scale.scale_
        model[name+"_w"]=solver.coef_[0]
        model[name+"_b"]=solver.intercept_
    return model


def center(x,ok):
    avg=(x*ok).sum(-1,keepdims=True)/ok.sum(-1,keepdims=True).clip(min=1)
    return (x-avg)*ok


def standard(x):
    return (x-x.mean(-1,keepdims=True))/x.std(-1,keepdims=True).clip(min=1e-10)


def aggregate(z,good,n):
    out={k:x[:,:,:n].sum(2) for k,x in z.items() if k not in ("similarity","pairs")}
    out["fusion"]=(standard(out["byte"])+standard(out["full"]))/2
    sim=z["similarity"][:,:,:n]
    count=good[:,:,:n].sum(2)
    pairs=z["pairs"][:,:,:n].sum(2)
    match=(sim.sum(2)/pairs.clip(min=1)).max(-1)
    match[~pairs.any(-1)]=-1
    return out,match,count


def infer(model,data,prior=None):
    panels,refs,q=data
    a=features(panels,refs,q)
    good=q!=""
    x=normalize(VEC.transform(q.ravel()).multiply(model["idf"]))
    byte=(x@model["coef"].T+model["bias"]).reshape(*q.shape,10)
    z=dict(byte=byte*good[...,None],cosine=center(a["cosine"],a["ok"]),similarity=a["cosine"]*a["ok"],pairs=a["ok"])
    if prior is not None:
        frozen=prior.vec.transform(q.ravel())@prior.w.T+prior.b
        z["frozen"]=frozen.reshape(*q.shape,10)*good[...,None]
    for name in VARIANTS:
        scaled=(a[name]-model[name+"_mean"])/model[name+"_scale"]
        scores=scaled@model[name+"_w"]+model[name+"_b"]
        z[name]=center(scores,a["single_ok" if name=="single" else "ok"])
    ensure(all(np.isfinite(v).all() for v in z.values()),"nonfinite")
    return {n:aggregate(z,good,n) for n in BUDGETS}
