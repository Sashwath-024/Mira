"""Panel-level estimands. Keep unknown scores outside all supervised metrics."""
import numpy as np
from scipy.special import softmax,log_softmax,logsumexp
from scipy.stats import binomtest
from sklearn.metrics import roc_auc_score
from .tasks import SEED
from .policy import N
from .collect import ensure

FAMILY=np.array([0,1,1,2,2,1,1,3,1,1])
LEVELS=(.5,.7,.9,.95)


def temperature(x):
    ensure(x.shape==(16,10,10),"calibration panels")
    return min((.125,.25,.5,1,2,4,8,16,32,64),
               key=lambda t:-np.diagonal(log_softmax(x/t,axis=-1),axis1=1,axis2=2).mean())


def interval(x):
    if len(x)<12:
        return None
    idx=np.random.default_rng(SEED).integers(0,len(x),(10000,len(x)))
    return np.quantile(np.asarray(x)[idx].mean(1),[.025,.975]).tolist()


def selective(hit,take):
    return dict(accepted=int(take.sum()),total=take.size,coverage=float(take.mean()),
        accuracy=float(hit[take].mean()) if take.any() else None,wrong=int((~hit&take).sum()),
        correct=int((hit&take).sum()),by_source=take.mean(0).tolist())


def metrics(x):
    ensure(x.ndim==3 and x.shape[1:]==(N,N) and np.isfinite(x).all(),"known grid only")
    pred=x.argmax(-1)
    prob=softmax(x,axis=-1)
    conf=prob.max(-1)
    hit=pred==np.arange(N)
    cm=np.eye(N,dtype=int)[pred].sum(0)
    recall=hit.mean(0)
    panel=hit.mean(1)
    bin_id=np.minimum(4,(conf*5).astype(int))
    err=np.bincount(bin_id.ravel(),weights=(conf-hit).ravel(),minlength=5)
    qwen=np.flatnonzero(FAMILY==1)
    pairs={}
    for i,j in ((1,2),(1,6),(5,6),(3,4),(8,9)):
        idx=[i,j]
        pairs[f"{i}-{j}"]=dict(exact=float(hit[:,idx].mean()),swaps=int(cm[i,j]+cm[j,i]),
                              restricted=float((x[:,idx][:,:,idx].argmax(2)==np.arange(2)).mean()))
    return dict(accuracy=float(hit.mean()),correct=int(hit.sum()),episodes=pred.size,interval=interval(panel),
        panels=panel.tolist(),worst=float(recall.min()),macro_f1=float((2*cm.diagonal()/(len(x)+cm.sum(0))).mean()),
        recall=recall.tolist(),confusion=cm.tolist(),precision=(cm.diagonal()/np.maximum(1,cm.sum(0))).tolist(),
        predicted=cm.sum(0).tolist(),pairs=pairs,family=float(((prob@np.eye(4)[FAMILY]).argmax(2)==FAMILY).mean()),
        qwen_restricted=float((x[:,qwen][:,:,qwen].argmax(2)==np.arange(len(qwen))).mean()),
        brier=float(np.square(prob-np.eye(N)).sum(-1).mean()),
        nll=float(-np.diagonal(log_softmax(x,axis=2),axis1=1,axis2=2).mean()),
        ece=float(abs(err).sum()/hit.size),bins=np.bincount(bin_id.ravel(),minlength=5).tolist(),
        selective={str(t):selective(hit,conf>=t) for t in LEVELS})


def primary(a,b):
    ensure(a.shape==b.shape==(40,N,N),"primary allocation")
    delta=(a[:,1].argmax(1)==1).astype(int)-(b[:,1].argmax(1)==1)
    w,l=int((delta>0).sum()),int((delta<0).sum())
    return dict(delta=float(delta.mean()),interval=interval(delta),wins=w,losses=l,ties=40-w-l,
                p=float(binomtest(w,w+l,.5).pvalue) if w+l else 1.,by_panel=delta.tolist())


def rejection(cal,known,unknown,t,dist):
    """Class-conditional rank eight of eight base panels, using unscaled scores."""
    ensure(cal.shape==(16,10,10) and known.shape==(40,10,10) and unknown.shape==(40,2,10),"open-set partitions")
    threshold=(1-np.diagonal(softmax(cal[:8],axis=2),axis1=1,axis2=2)).max(0)
    sets=[1-softmax(x,axis=2)<=threshold for x in (known,unknown)]
    result=dict(class_cutoffs=threshold.tolist(),inclusion=float(np.diagonal(sets[0],axis1=1,axis2=2).mean()),
                mean_size=float(sets[0].sum(-1).mean()),rules={})
    for name in ("confidence","energy","distance","singleton"):
        if name=="confidence":
            values=[1-softmax(x/t,axis=2).max(-1) for x in (cal,known,unknown)]
            cut=1-.90
        if name=="energy":
            values=[-t*logsumexp(x/t,axis=2) for x in (cal,known,unknown)]
        if name=="distance":
            values=dist
        if name in ("distance","energy"):
            cut=float(np.quantile(values[0],.9,method="higher"))
        if name=="singleton":
            keep,admit=[s.sum(-1)==1 for s in sets]
            pred=sets[0].argmax(2)
            cut=None
        else:
            keep,admit=[s<=cut for s in values[1:]]
            pred=known.argmax(2)
        rec=result["rules"][name]=dict(cut=cut,known=selective(pred==np.arange(10),keep),
             false_reject=float(1-keep.mean()),false_accept=admit.mean(0).tolist(),
             accepted_unknown=admit.sum(0).tolist(),unknown_per_family=len(admit))
        if name!="singleton":
            rec["auroc"]=[float(roc_auc_score(np.r_[np.zeros(known.shape[0]*N),np.ones(len(unknown))],
                        np.r_[values[1].ravel(),values[2][:,i]])) for i in range(2)]
    return result


def stop(z4,z8,other,attn,ablate,strict):
    """Conservative veto checks branch agreement and leave-one-probe stability."""
    leader=z8.argmax(-1)
    agree=(leader==other.argmax(-1))&(leader==attn.argmax(-1))
    stable=(leader[...,None]==ablate.argmax(-1)).all(-1)
    keep=(z4.argmax(-1)==leader)&(softmax(z8,axis=-1).max(-1)>=.9)
    if strict:
        keep&=agree&stable
    report=selective(leader==np.arange(N),keep)
    report.update(disagreement=float(1-agree.mean()),unstable=float(1-stable.mean()))
    return report


def transitions(z4,z8):
    old,new=z4.argmax(2),z8.argmax(2)
    i=np.arange(10)
    return dict(changes=int((old!=new).sum()),right_to_wrong=int(((old==i)&(new!=i)).sum()),
                wrong_to_right=int(((old!=i)&(new==i)).sum()),
                wrong_to_other=int(((old!=i)&(new!=i)&(old!=new)).sum()))
