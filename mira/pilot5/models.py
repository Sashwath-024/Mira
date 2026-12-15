"""Flat, specialized and family-conditional scoring. Inputs are redacted responses and verifier flags."""
import numpy as np
from scipy.sparse import hstack,csr_matrix
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from .evidence import Blocks,FIT,forms,ensure

FAMILIES=np.array([0,1,1,2,2,1,1,3])
HARD=(1,6)


def fit(x,y):
    model=LogisticRegression(alpha=1.,max_iter=600).fit(x,y)
    ensure(model.n_iter_.max()<600,"convergence")
    return model


def decision(model,x):
    y=model.decision_function(x)
    return y if y.ndim==2 else np.column_stack([-y,y])*.5


def matrix(a,b,ids=None):
    index=np.arange(len(a.labels)).reshape(a.shape)
    if ids is not None:
        index=index[ids]
    index=index.ravel()
    texts=np.concatenate([q.texts[index] for q in (a,b)])
    flags=np.concatenate([q.flags[index] for q in (a,b)])
    good=np.concatenate([q.good[index] for q in (a,b)])
    labels=np.tile(a.labels[index],2)
    return texts[good],flags[good],labels[good]


def gram(text):
    return TfidfVectorizer(analyzer="char",ngram_range=(3,5),max_features=8000,lowercase=False).fit(text)


def joint(x,f):
    return hstack([x,csr_matrix(f)],format="csr")


class Bank:
    def __init__(self,a,b,panels=None,full=False):
        text,flags,y=matrix(a,b,panels)
        self.vec=gram(text)
        x=self.vec.transform(text)
        self.raw=fit(x,y)
        self.joint=fit(joint(x,flags),y)
        self.full=full
        if full:
            ensure(a.ids==list(range(8)),"full catalogue")
            self.behaviour=fit(flags,y)
            self.norm=gram([forms(t)["normalized"] for t in text])
            self.normalized=fit(self.norm.transform([forms(t)["normalized"] for t in text]),y)
            self.family=fit(x,FAMILIES[y])
            self.experts={}
            for pair in [(1,2,5,6),(3,4),HARD]:
                mask=np.isin(y,pair)
                self.experts[pair]=fit(x[mask],y[mask])

    def predict(self,b):
        x=self.vec.transform(b.texts)
        out=dict(raw=decision(self.raw,x),joint=decision(self.joint,joint(x,b.flags)))
        if self.full:
            normalized=[forms(t)["normalized"] for t in b.texts]
            out.update(behaviour=decision(self.behaviour,b.flags),
                       normalized=decision(self.normalized,self.norm.transform(normalized)),
                       processed=decision(self.raw,self.vec.transform(normalized)),family=decision(self.family,x))
            for pair,model in self.experts.items():
                out[pair]=decision(model,x)
        return {k:(v*b.good[:,None]).reshape(*b.shape,-1) for k,v in out.items()}


def pool(x,n):
    """Group only disjoint panels, without duplicating or wrapping an answer."""
    if n<=8:
        return x[:,:,:n]
    g=n//8
    a,b,_,c=x.shape
    return x[:a//g*g].reshape(a//g,g,b,8,c).transpose(0,2,1,3,4).reshape(-1,b,n,c)


def hierarchic(bundle):
    """Log mass per family and conditional scores within each family."""
    from scipy.special import log_softmax
    x=bundle["family"][:,:,FAMILIES].copy()
    for pair in [(1,2,5,6),(3,4)]:
        x[:,:,list(pair)]+=log_softmax(bundle[pair],axis=-1)
    return x


def specialist(flat,pair):
    """Rerank only when the top two candidates are exactly the designated pair."""
    from scipy.special import logsumexp,log_softmax
    out=flat.copy()
    match=(np.sort(np.argsort(-flat,axis=-1,kind="stable")[:,:,:2],axis=-1)==HARD).all(-1)
    # Preserve their combined mass. The larger score remains above the old runner-up.
    value=logsumexp(flat[:,:,list(HARD)],axis=-1,keepdims=True)+log_softmax(pair,axis=-1)
    out[:,:,list(HARD)]=np.where(match[:,:,None],value,flat[:,:,list(HARD)])
    return out,match


def scores(pred,n,w):
    z={k:pool(x,n).sum(2) for k,x in pred.items()}
    z["selected"]=(1-w)*z["raw"]+w*z["joint"]
    if HARD in z:
        z["hierarchy"]=hierarchic(z)
        # Hard family routing is a decision rule only. No confidence scores for it.
        selected=z["family"].argmax(-1)
        z["hard_family"]=np.where(selected[:,:,None]==FAMILIES,z["hierarchy"],-1e6)
        z["specialist"],mask=specialist(z["raw"],z[HARD])
        z["equal"]=(z["raw"]+z["joint"])/2
    return {k:x for k,x in z.items() if isinstance(k,str) and k!="family"}


def training(ids=range(8)):
    return tuple(Blocks(FIT,ids,e) for e in ("base","repeat","tight"))
