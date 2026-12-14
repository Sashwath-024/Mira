import numpy as np
from scipy.special import softmax,log_softmax
from .tasks import C

BOOT=np.random.default_rng(C["seed"]).integers(0,16,(10000,16))
SIGNS=((np.arange(65536)[:,None]>>np.arange(16))&1)*2-1


def interval(p):
    return np.quantile(np.array(p)[BOOT].mean(axis=1),[.025,.975]).tolist()


def compare(left,right):
    diff=np.array(left)-np.array(right)
    return dict(delta=float(diff.mean()),ci=interval(diff),by_panel=diff.tolist(),
                p=float(np.mean(abs(SIGNS@diff)>=abs(diff.sum())-1e-9)))


def summary(logits):
    if not np.isfinite(logits).all():
        raise ValueError("invalid scores")
    n,m,r,_=logits.shape
    truth=np.arange(m)[None,:,None]
    pred=logits.argmax(-1)
    hit=pred==truth
    panel=hit.mean(axis=(1,2))
    cm=np.eye(m)[pred].mean(2).sum(0)
    macro=np.mean(2*cm.diagonal()/(cm.sum(0)+cm.sum(1)))
    p=softmax(logits,axis=-1)
    target=np.eye(m)[None,:,None,:]
    conf=p.max(-1)
    bins=np.minimum((conf*5).astype(int),4)
    err=np.bincount(bins.ravel(),weights=(conf-hit).ravel())
    return dict(accuracy=float(panel.mean()),panels=panel.tolist(),ci=interval(panel) if n==16 else None,
                macro_f1=float(macro),recall=(cm.diagonal()/n).tolist(),confusion=cm.tolist(),
                nll=float(-(target*log_softmax(logits,axis=-1)).sum(-1).mean()),
                brier=float(np.square(p-target).sum(-1).mean()),ece=float(abs(err).sum()/hit.size),
                coverage=1.,episodes=n*m,orders=r)


def pairs(logits):
    result={}
    for i,j in [(1,2),(5,6),(3,4),(1,5),(2,6)]:
        sub=logits[:,[i,j]]
        restricted=sub[:,:,:,[i,j]]
        correct=(sub.argmax(-1)==np.array([i,j])[None,:,None]).mean((1,2))
        result[f"{i}-{j}"]=dict(eight_way=float(correct.mean()),panels=correct.tolist(),
            swaps=float((sub.argmax(-1)==np.array([j,i])[None,:,None]).mean()),
            restricted=float((restricted.argmax(-1)==np.arange(2)[None,:,None]).mean()))
    return result
