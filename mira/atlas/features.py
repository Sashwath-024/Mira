"""MIRA controls from full responses and identical neural token spans."""
import numpy as np
import sys,re
from sklearn.feature_extraction.text import TfidfTransformer
from sklearn.preprocessing import StandardScaler,normalize
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_limits
from .data import rows,ROOT,ensure,digest,save,file,REPORT
from mira.single.models import VEC,shape
from mira.storage import direct


def fit_lr(x,y):
    clf=LogisticRegression(alpha=1.,max_iter=800,tol=1e-5).fit(x,y)
    ensure(clf.n_iter_.max()<800 and np.array_equal(clf.classes_,np.arange(5)),"fit")
    return clf.coef_,clf.intercept_


def train(tr):
    y=[r[4] for r in tr]
    out={}
    for name,col in (("full",5),("short",7)):
        x=VEC.transform([r[col] for r in tr])
        tf=TfidfTransformer(sublinear_tf=True)
        mat=tf.fit_transform(x)
        out[name+"_idf"]=tf.idf_
        out[name+"_w"],out[name+"_b"]=fit_lr(mat,y)
    sc=StandardScaler()
    out["shape_w"],out["shape_b"]=fit_lr(sc.fit_transform([shape(r[5]) for r in tr]),y)
    out["mu"],out["sd"]=sc.mean_,sc.scale_
    return out


def predict(p,texts,short):
    result={}
    for name,ts in (("full",texts),("short",short)):
        x=VEC.transform(ts)
        x.data=np.log(x.data)+1
        result[name]=normalize(x.multiply(p[name+"_idf"]))@p[name+"_w"].T+p[name+"_b"]
    result["shape"]=((np.array([shape(t) for t in texts])-p["mu"])/p["sd"])@p["shape_w"].T+p["shape_b"]
    return result


def main(name):
    ensure(re.fullmatch("atlas-[0-9]+",name),"run")
    run=direct(ROOT/"runs"/name)
    ensure(file(run/"start.json")["data"]==digest(REPORT),"paired data")
    tr=[r for r in rows() if r[0]=="train"]
    p=train(tr)
    target=run/"features.npz"
    if target.exists():
        with np.load(target,allow_pickle=False) as f:
            for k,v in p.items():
                np.testing.assert_array_equal(f[k],v)
    else:
        np.savez_compressed(target,**p)
        save(run/"features.json",dict(sha=digest(target)))
    print("Character and shape controls fitted")


if __name__=="__main__":
    with threadpool_limits(limits=1):
        main(sys.argv[1])
