from collections import Counter
import numpy as np
from scipy.special import softmax,log_softmax
from sklearn.metrics import roc_auc_score
from .models import FAMILIES
from .tasks import SEED

BUDGETS=(1,2,4,8,16,24,32,64)
LEVELS=(.50,.70,.90,.95)


def ci(v):
    if len(v)<12:
        return None
    boot=np.random.default_rng(SEED).integers(len(v),size=(10000,len(v)))
    return np.quantile(np.asarray(v)[boot].mean(1),[.025,.975]).tolist()


def contrast(left,right):
    """Exact two-sided panel sign enumeration by dynamic programming."""
    diff=np.asarray(left)-np.asarray(right)
    count=np.rint(8*diff).astype(int)
    if not np.allclose(count,8*diff):
        raise ValueError("expected eight balanced decisions")
    states=Counter({0:1})
    for x in count.tolist():
        nxt=Counter()
        for a,n in states.items():
            nxt[a+x]+=n
            nxt[a-x]+=n
        states=nxt
    p=sum(n for a,n in states.items() if abs(a)>=abs(count.sum()))/(2**len(count))
    return dict(delta=float(diff.mean()),ci=ci(diff),p=p,deltas=diff.tolist(),clusters=len(diff))


def nll(x):
    return float(-np.diagonal(log_softmax(x,axis=-1),axis1=1,axis2=2).mean())


def temperature(x):
    return min((.125,.25,.5,1.,2.,4.,8.,16.,32.,64.),key=lambda t:nll(x/t))


def selective(correct,accept):
    return dict(coverage=float(accept.mean()),accepted=int(accept.sum()),
                correct=int(correct[accept].sum()),total=accept.size,
                accuracy=float(correct[accept].mean()) if accept.any() else None,
                coverage_by_class=accept.mean(0).tolist())


def summary(x,details=True):
    if not np.isfinite(x).all() or x.shape[1]!=x.shape[2]:
        raise ValueError("invalid scores")
    m=x.shape[1]
    label=np.arange(m)[None,:]
    pred=x.argmax(2)
    prob=softmax(x,axis=2)
    correct=pred==label
    panel=correct.mean(1)
    matrix=np.eye(m,dtype=int)[pred].sum(0)
    conf=prob.max(2)
    bins=np.minimum((conf*5).astype(int),4)
    residual=np.bincount(bins.ravel(),weights=(conf-correct).ravel(),minlength=5)
    out=dict(accuracy=float(correct.mean()),macro_f1=float((2*matrix.diagonal()/(matrix.sum(0)+matrix.sum(1))).mean()),
        coverage=1.,ece=float(abs(residual).sum()/correct.size),nll=nll(x),
        brier=float(np.square(prob-np.eye(m)[None]).sum(2).mean()))
    if not details:
        return out
    out.update(confusion=matrix.tolist(),episodes=correct.size,recall=correct.mean(0).tolist(),panels=panel.tolist(),
               ci=ci(panel),bin_counts=np.bincount(bins.ravel(),minlength=5).tolist(),
               selective={str(t):selective(correct,conf>=t) for t in LEVELS})
    if m==8:
        family=np.eye(4)[FAMILIES]
        out.update(family_accuracy=float(((prob@family).argmax(-1)==FAMILIES).mean()),pairs={})
        for ids in [(1,6),(1,2),(5,6),(3,4),(1,2,5,6)]:
            sub=x[:,list(ids)]
            out["pairs"]["-".join(map(str,ids))]=dict(exact=float(correct[:,list(ids)].mean()),
                restricted=float((sub[:,:,list(ids)].argmax(2)==np.arange(len(ids))).mean()),
                within_errors=int((np.isin(pred[:,list(ids)],ids)&~correct[:,list(ids)]).sum()))
    return out


def rejection(known,unknown):
    a=softmax(known,axis=-1).max(-1)
    b=softmax(unknown,axis=-1).max(-1)
    lab=np.r_[np.ones(a.size),np.zeros(b.size)]
    hit=known.argmax(-1)==np.arange(a.shape[1])
    return dict(auroc=float(roc_auc_score(lab,np.r_[a.ravel(),b.ravel()])),
                unknown_count=b.size,false_accept=float((b>=.9).mean()),known=selective(hit,a>=.9),
                forced_unknown_labels=np.bincount(unknown.argmax(-1).ravel(),minlength=known.shape[-1]).tolist())


def stop(trace):
    """Report stopping on eight-slot panels or disjoint blocks of eight panels."""
    shape=next(iter(trace.values())).shape[:2]
    calls=np.full(shape,max(trace))
    result=np.full(shape,-1)
    last=None
    for n,x in sorted(trace.items()):
        lead=x.argmax(-1)
        if n>=4:
            accept=(result<0)&(lead==last)&(softmax(x,axis=2).max(2)>=.90)
            calls[accept]=n
            result[accept]=lead[accept]
        last=lead
    out=selective(result==np.arange(shape[1]),result>=0)
    out.update(mean_slots=float(calls.mean()),accepted_correct_fraction=out["correct"]/out["total"])
    return out
