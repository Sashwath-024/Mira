"""Fit two specialists and a separate outlier score. No test outcomes used."""
import numpy as np
from scipy.special import softmax
from threadpoolctl import threadpool_limits
from mira.diverse.linear import apply,featurize,folder
from mira.diverse.fusion import params,RESULT
from .data import ROOT,read,direct,ensure,save,digest,file,AUDIT,staging

RUN=ROOT/"runs/fresh-8217"
FIT=ROOT/"reports/fresh-fit.json"
KINDS=("word","char","background")

def fit(kind,data):
    binary=kind=="background"
    names=("negative","positive") if binary else ("train",)
    tr=[[s,"chat","all",g,k,y,"0",t] for s,g,k,y,t in data if s in names]
    ensure(set(r[5] for r in tr)==set(range(2 if binary else 3)),"classes")
    p,info=featurize("word" if binary else kind,tr)
    dst=direct(RUN/(kind+".npz"))
    with staging(dst) as tmp:
        with tmp.open("wb") as f:
            np.savez_compressed(f,**p)
    return dict(sha=digest(dst),**info)

def load(info):
    a=file(RESULT)
    run=folder(a["run"])
    ensure(digest(run/"word.npz")==a["linear"]["word"]["sha"]==info["base"],"reference")
    models={"base":params(run,"word")}
    for k in KINDS:
        p=direct(RUN/(k+".npz"))
        ensure(digest(p)==info[k]["sha"],"specialist")
        with np.load(p,allow_pickle=False) as a:
            models[k]=dict(a)
    return models

def evidence(models,ts):
    def block(k):
        return np.vstack([apply("char" if k=="char" else "word",models[k],ts[i:i+128]) for i in range(0,len(ts),128)])
    b=block("background")
    w,c=block("word")[:,:3],block("char")[:,:3]
    return dict(base=block("base"),word=w,char=c,mean=(w+c)/2,odds=b[:,0]-b[:,1])

def candidates():
    yield ("word",0,False)
    for k in ("word","char","mean"):
        for a in (.25,.5,1,2):
            for fixed in (False,True):
                yield (k,a,fixed)

def combine(v,choice):
    k,a,fixed=choice
    z=v["base"].copy()
    mass=softmax(z,axis=1)
    z[:,:3]+=a*(v[k]-v[k].mean(1,keepdims=True))
    if fixed:
        mass[:,:3]=mass[:,:3].sum(1,keepdims=True)*softmax(z[:,:3],axis=1)
        return mass
    return softmax(z,axis=1)

def methods(v,choice):
    old=softmax(v["base"],axis=1)
    new=combine(v,choice)
    confidence=np.log(new.max(1))
    return {"base":(old,np.log(old.max(1))),"specialist":(new,confidence),
            "background":(new,confidence+.5*v["odds"])}

def cut(score,y):
    labels,rev,n=np.unique(y,return_inverse=True,return_counts=True)
    idx=np.argsort(score)
    w=1/(len(labels)*n[rev])
    return float(score[idx[np.searchsorted(w[idx].cumsum(),.2-1e-12)]])

def tune(models,data):
    def get(s):
        a=[r for r in data if r[0]==s]
        return evidence(models,[r[4] for r in a]),np.array([r[3] for r in a])
    v,y=get("dev")
    grid=[]
    for choice in candidates():
        correct=combine(v,choice).argmax(1)==y
        rec=[float(correct[y==i].mean()) for i in range(3)]
        grid.append(dict(choice=choice,recall=rec,macro=sum(rec)/3))
    best=max(grid,key=lambda row:row["macro"])["choice"]
    v,y=get("cal")
    cuts={k:cut(score,y) for k,(_,score) in methods(v,best).items()}
    return dict(choice=best,grid=grid,cuts=cuts)

def main():
    direct(RUN).mkdir(exist_ok=True)
    ensure(not FIT.exists(),"already frozen")
    data=read()
    info=dict(base=file(RESULT)["linear"]["word"]["sha"],audit=digest(AUDIT))
    for k in KINDS:
        info[k]=fit(k,data)
        print(k,info[k])
    info.update(tune(load(info),data))
    save(FIT,info)
    print(info["choice"],info["cuts"])

if __name__=="__main__":
    with threadpool_limits(limits=1):
        main()
