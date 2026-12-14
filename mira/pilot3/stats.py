"""Score once per source and panel. Repeated orderings estimate the policy expectation."""
from itertools import product
import numpy as np
from scipy.special import softmax, log_softmax
from .tasks import C

BOOT=np.random.default_rng(C["seed"]).integers(0,10,(10000,10))
SIGNS=np.array(list(product((-1,1),repeat=10)))


def interval(x):
    return np.quantile(np.asarray(x)[BOOT].mean(axis=1),[.025,.975]).tolist()


def compare(a,b):
    diff=np.array(a["panels"])-np.array(b["panels"])
    return dict(delta=float(diff.mean()),ci=interval(diff),panel_delta=diff.tolist(),
                p=float((abs(SIGNS@diff)>=abs(diff.sum())-1e-10).mean()))


def uncertainty(logits):
    prob=softmax(logits,axis=-1)
    truth=np.eye(5)[None,:,None,:]
    confidence=prob.max(-1)
    hits=prob.argmax(-1)==np.arange(5)[None,:,None]
    bins=np.minimum(4,np.floor(confidence*5).astype(int))
    counts=np.bincount(bins.ravel(),minlength=5)
    errors=np.bincount(bins.ravel(),weights=(hits-confidence).ravel(),minlength=5)
    return dict(nll=float(-(log_softmax(logits,axis=-1)*truth).sum(-1).mean()),
                brier=float(np.square(prob-truth).sum(-1).mean()),ece=float(abs(errors).sum()/hits.size),
                bin_counts=counts.tolist())


def score(logits):
    # Shape = held panel, actual source, replicate (orders or queries), estimated source.
    if logits.shape[:2]!=(10,5) or logits.shape[-1]!=5 or not np.isfinite(logits).all():
        raise ValueError("Invalid prediction grid")
    pred=logits.argmax(-1)
    cm=np.eye(5)[pred].mean(2)
    panels=cm.trace(axis1=1,axis2=2)/5
    matrix=cm.sum(0)
    f1=2*matrix.diagonal()/(matrix.sum(0)+matrix.sum(1))
    return dict(accuracy=float(panels.mean()),ci=interval(panels),macro_f1=float(f1.mean()),
                recall=(matrix.diagonal()/10).tolist(),confusion=matrix.tolist(),panels=panels.tolist(),
                replicates=logits.shape[2],coverage=1.0)


def holm_two(a,b):
    first,second=sorted((a,b),key=lambda x:x["p"])
    first["holm"]=min(1.,2*first["p"])
    second["holm"]=max(first["holm"],second["p"])
