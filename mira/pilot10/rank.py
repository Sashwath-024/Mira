"""Out-of-fold task utility. No assessment or calibration input."""
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_limits
from mira.pilot8.model import features,load,center
from mira.pilot8.tasks import KINDS,GRID
from mira.pilot8.collect import save,ROOT,ensure

RANK=ROOT/"reports/pilot10-ranking.json"


def slot(p):
    return np.array([KINDS.index(x["kind"]) for x in GRID[p]])


def main():
    a=features(*load("dev"))
    x=a["full"]
    keep=a["ok"]
    y=np.broadcast_to(np.eye(10,dtype=bool)[None,:,None,:],keep.shape)
    scores=np.zeros(keep.shape)
    for f in range(4):
        test=np.arange(16)%4==f
        train=keep&~test[:,None,None,None]
        scale=StandardScaler().fit(x[train])
        model=LogisticRegression(alpha=1.,class_weight="balanced",max_iter=800).fit(scale.transform(x[train]),y[train])
        ensure(model.n_iter_.max()<800,"fit")
        z=model.decision_function(scale.transform(x[test].reshape(-1,x.shape[-1]))).reshape(keep[test].shape)
        scores[test]=center(z,keep[test])
    ordered=np.stack([scores[p].transpose(1,0,2)[slot(p).argsort()] for p in range(16)])
    win=ordered.diagonal(axis1=2,axis2=3)[...,None]>ordered
    utility=(win.sum(-1)==9).mean((0,2))
    freq=win.mean(0)
    order=np.argsort(-utility,kind="stable")
    save(RANK,dict(order=order.tolist(),kinds=[KINDS[i] for i in order],
                   utility=utility.tolist(),pair=((freq+freq.transpose(0,2,1))/2).tolist()))
    print(order,utility)


if __name__=="__main__":
    with threadpool_limits(limits=1):
        main()
