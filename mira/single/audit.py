"""Exact and high-similarity leakage flags without deleting original rows."""
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from .data import BASE,ROOT,save,file,digest,dataset,norm,ensure


def audit(x,s):
    tr=(s=="fit")
    ref={norm(t) for t in x[tr]}
    exact=np.isin([norm(t) for t in x],list(ref))
    near=exact.copy()
    unique=list(sorted(ref))
    vec=TfidfVectorizer(analyzer="char",ngram_range=(4,4),dtype=np.float32,min_df=1)
    bank=vec.fit_transform(unique).T.tocsr()
    ix=np.where(~exact)[0]
    for start in range(0,len(ix),96):
        batch=ix[start:start+96]
        z=vec.transform([norm(x[i]) for i in batch])@bank
        near[batch]=z.max(1).toarray().ravel()>=.90
    return exact,near


if __name__=="__main__":
    x,y,s,k,d=dataset()
    exact,near=audit(x,s)
    save(BASE/"overlap.json",dict(exact=exact.tolist(),near=near.tolist(),data=digest(ROOT/"reports/single-data.json")))
    print([(name,int(exact[s==name].sum()),int(near[s==name].sum())) for name in ("test","novel")])
