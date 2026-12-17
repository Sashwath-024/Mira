"""Paired conditional inference. Hold the assessed deployments fixed."""
from collections import Counter
import numpy as np
from sklearn.metrics import roc_auc_score
from mira.pilot6.stats import FAMILY,selective
from .collect import ensure
from .tasks import SEED


def signflip(d):
    dist=Counter({0:1})
    for delta in map(int,d):
        new=Counter()
        for value,n in dist.items():
            new[value+delta]+=n
            new[value-delta]+=n
        dist=new
    return sum(n for value,n in dist.items() if abs(value)>=abs(sum(d)))/2**len(d)


def interval(x):
    ensure(len(x)==56,"assessment panels")
    rng=np.random.default_rng(SEED)
    idx=np.concatenate([2*rng.integers(28,size=(10000,28))+i for i in range(2)],1)
    return np.quantile(x[idx].mean(1),[.025,.975]).tolist()


def recognition(b):
    pred=b["pred"][:,:10]
    truth=np.arange(10)
    hit=pred==truth
    conf=b["confidence"][:,:10]
    confusion=(np.eye(10,dtype=int)[pred]).sum(0)
    return dict(correct=int(hit.sum()),accuracy=float(hit.mean()),interval=interval(hit.mean(1)),
        family=float((FAMILY[pred]==FAMILY).mean()),recall=hit.mean(0).tolist(),worst=float(hit.mean(0).min()),
        instruction=[float(hit[i::2].mean()) for i in range(2)],confusion=confusion.tolist(),
        high_errors=int(((conf>=.9)&~hit).sum()),tokens=float(b["tokens"][:,:10].mean()),
        slots=float(b["slots"][:,:10].mean()),valid=float(b["count"][:,:10].mean()),
        empty=int((b["count"]==0).sum()),unknown_pred=[np.bincount(col,minlength=10).tolist()
                                                      for col in b["pred"][:,10:].T])


def rejection(b,s,cut):
    take=(s<=cut)&(b["count"]>0)
    known=take[:,:10]
    unknown=take[:,10:]
    hit=b["pred"][:,:10]==np.arange(10)
    # Ranked sensitivity only. Empty episodes rank last even for reversed confidence.
    score=np.where(b["count"]>0,s,np.max(s)+1.)
    a=score[:,:10].ravel()
    ref=np.sort(a)[503]
    auc=[]
    for col in score[:,10:].T:
        auc.append(float(roc_auc_score(np.r_[np.zeros(a.size),np.ones(len(col))],np.r_[a,col])))
    return dict(cut=cut,known=selective(hit,known),correct_accept=float((hit&known).mean()),
        false_reject=float(1-known.mean()),fa=float(unknown.mean()),accepted=unknown.sum(0).tolist(),
        interval=interval(unknown.mean(1)),by_instruction=[float(unknown[i::2].mean()) for i in range(2)],
        confident_false=(unknown&(b["confidence"][:,10:]>=.9)).sum(0).tolist(),
        confident_wrong=int((known&~hit&(b["confidence"][:,:10]>=.9)).sum()),auroc=auc,
        posthoc_coverage=float(((a<=ref)&(b["count"][:,:10].ravel()>0)).mean()),
        posthoc_fa=((score[:,10:]<=ref)&(b["count"][:,10:]>0)).mean(0).tolist()),take


def compare(a,b,base,new,quality):
    d=a[:,10:].astype(int)-b[:,10:].astype(int)
    change=d.sum(1)
    ci=interval(d.mean(1))
    p=signflip(change)
    x,y=base["known"],new["known"]
    tests=dict(quality=quality,gain=d.mean()>=.15,interval=ci[0]>0,p=p<.05,per_unknown=d.mean(0).min()>=-.05,
        coverage=y["coverage"]>=.85,comparable=abs(x["coverage"]-y["coverage"])<=.05+1e-12,
        each=min(y["by_source"])>=.65,selective=y["accuracy"] is not None and x["accuracy"] is not None
        and y["accuracy"]>=x["accuracy"]-.02,correct=new["correct_accept"]>=base["correct_accept"]-.02)
    return dict(reduction=float(d.mean()),per_source=d.mean(0).tolist(),interval=ci,p=p,
        panels=change.tolist(),wins=int((d>0).sum()),losses=int((d<0).sum()),ties=int((d==0).sum()),
        gates={k:bool(v) for k,v in tests.items()},eligible_for_replication=all(tests.values()),
        operational=max(new["accepted"])<=.05*len(d))


def versus(a,b):
    x=a[:,:10]==np.arange(10)
    y=b[:,:10]==np.arange(10)
    return dict(recovered=int((x&~y).sum()),regressed=int((~x&y).sum()),
        delta=float(x.mean()-y.mean()),interval=interval(x.mean(1)-y.mean(1)),
        worst_change=float((x.mean(0)-y.mean(0)).min()))
