"""Reconstruct the original frozen linear scores and verify historical replay."""
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from mira.pilot6.data import Rows
from mira.pilot6.tasks import TEST,DEV
from .collect import ROOT,digest,file,ensure,direct

RUN=ROOT/"runs/p6-1797449434883419700"


class Frozen:
    def __init__(self):
        for name in ("linear.npz","decisions.npz"):
            ensure(digest(direct(RUN/name))==file(ROOT/"reports/pilot6.json")["hashes"][name],"artifact")
        with np.load(RUN/"linear.npz",allow_pickle=False) as f:
            self.vec=TfidfVectorizer(analyzer="char",ngram_range=(3,5),lowercase=False,
                vocabulary={s:i for i,s in enumerate(f["terms"])})
            self.vec.idf_=f["idf"]
            self.b=f["intercept"]
            self.w=f["coef"]
            self.centers=f["centers"]

    def encode(self,r):
        x=self.vec.transform(r.text)
        ok=r.good[:,None]
        scores=(x@self.w.T+self.b)*ok
        d=np.asarray(x.multiply(x).sum(1))+(self.centers**2).sum(1)-2*(x@self.centers.T)
        shape=np.array([[np.log1p(len(t)),t.count("\n")/max(1,len(t)),
                         sum(c.isalpha() for c in t)/max(1,len(t)),float(chr(96)*3 in t)] for t in r.text])
        return dict(z=scores.reshape(*r.shape,10),d=(d*ok).reshape(*r.shape,10),
                    shape=shape.reshape(*r.shape,4),ok=r.good.reshape(r.shape),kind=r.kind,cost=r.cost)

    def verify(self):
        r=Rows(TEST,range(10),"blind")
        z=self.encode(r)["z"]
        with np.load(RUN/"decisions.npz",allow_pickle=False) as f:
            np.testing.assert_allclose(z,f["blind-single"],rtol=1e-10,atol=1e-10)
        return r

    def reference(self):
        blocks=[self.encode(Rows(DEV,range(10),e)) for e in ("base","tight")]
        a=np.concatenate([np.concatenate([b["z"],b["d"],b["shape"]],-1) for b in blocks])
        ok=np.concatenate([b["ok"] for b in blocks])
        ref=[]
        for i in range(10):
            x=a[:,i][ok[:,i]][:,[i,i+10,20,21,22,23]]
            ref.append(x.mean(0))
        ref=np.array(ref)
        return .8*ref+.2*ref.mean(0)
