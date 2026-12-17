"""No unknown-family identity, task kind, token count or runtime features."""
import numpy as np
from scipy.special import softmax
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from .collect import ensure


def summarize(b,selected,ref):
    ok=selected&b["ok"]
    count=ok.sum(2)
    denom=count.clip(min=1)
    def total(x):
        return np.where(ok[...,None],x,0).sum(2)
    z=total(b["z"])
    pred=z.argmax(-1)
    def candidate(x):
        return np.take_along_axis(x,pred[...,None],-1)[...,0]
    p=softmax(z,axis=-1)
    d=total(b["d"])/denom[...,None]
    vote=((b["z"].argmax(-1)==pred[...,None])&ok).sum(2)/denom
    top=np.sort(z,axis=-1)
    text=total(b["shape"])/denom[...,None]
    spread=np.sqrt((total(b["shape"]**2)/denom[...,None]-text**2).clip(min=0))
    profile=np.concatenate([(top[...,-1]/denom)[...,None],candidate(d)[...,None],text],-1)
    others=np.stack([p.max(-1),(top[...,-1]-top[...,-2])/denom,z.std(-1)/denom,
                     vote,d.min(-1),candidate(d)-d.min(-1),d.std(-1)],-1)
    x=np.concatenate([profile,profile-ref[pred],spread,others],-1)
    return dict(x=x,pred=pred,count=count,confidence=p.max(-1),distance=d.min(-1),
                tokens=(selected*b["cost"]).sum(2),slots=selected.sum(2))


def train(dev):
    x=dev["x"]
    ensure(x.shape[:2]==(12,12),"wrong training partition")
    models={}
    for name,ids in (("pooled",[10,11]),("tiny_only",[10]),("danube_only",[11])):
        sel=[*range(10),*ids]
        keep=dev["count"][:,sel]>0
        y=np.broadcast_to(np.array(sel)>=10,keep.shape)
        clf=make_pipeline(StandardScaler(),LogisticRegression(alpha=1.,class_weight="balanced",max_iter=500))
        clf.fit(x[:,sel][keep],y[keep])
        ensure(clf[-1].n_iter_.max()<500,"convergence")
        models[name]=clf
    return models


def scores(b,models):
    p=b["confidence"]
    out=dict(confidence=1-p,reverse=p,distance=b["distance"])
    for name,model in models.items():
        out[name]=model.decision_function(b["x"].reshape(p.size,-1)).reshape(p.shape)
    for v in out.values():
        ensure(np.isfinite(v).all(),"nonfinite")
    return out


def cutoff(a,count):
    ensure(a.shape==(12,10),"calibration")
    return float(np.sort(np.where(count>0,a,np.inf),axis=None)[107])
