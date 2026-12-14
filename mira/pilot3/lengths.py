"""Post hoc sensitivity checks. All transformations fit inside the outer fold."""
import json
from collections import defaultdict
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits
from mira.pilot2.audit import snapshot, clean, normalized, groups
from mira.pilot2.collect import LABELS, ROOT
from mira.storage import atomic_text


def design(text):
    x=np.log1p([len(t) for t in text])
    return np.c_[x,x*x,x**3]


def residual(train, test, a, b):
    """Remove least-squares conditional feature means under a log-length cubic."""
    u,v=design(train),design(test)
    u=np.c_[np.ones(len(u)),u]
    v=np.c_[np.ones(len(v)),v]
    beta=np.linalg.pinv(u) @ a
    return a.toarray()-u@beta,b.toarray()-v@beta


def metric(y,p,w):
    return dict(accuracy=accuracy_score(y,p,sample_weight=w),
                macro_f1=f1_score(y,p,sample_weight=w,average="macro",zero_division=0))


def match_weights(text,y,domain):
    # Full matching with mass equal to the smallest class count in each stratum.
    bins=defaultdict(list)
    for i,t in enumerate(text):
        bins[(domain[i],int(np.log(max(1,len(t)))/np.log(1.25)))].append(i)
    w=np.zeros(len(y))
    for ids in bins.values():
        counts=np.bincount(y[ids],minlength=len(LABELS))
        w[ids]=counts.min()/counts[y[ids]]
    return w


def compare(text, y, domain, matched=False):
    y=np.asarray(y)
    domain=np.asarray(domain)
    w=match_weights(text,y,domain) if matched else np.ones(len(y))
    keep=w>0
    text=np.asarray(text)[keep]
    y,domain,w=y[keep],domain[keep],w[keep]
    predictions={k:np.full(len(y),-1) for k in ("length","char","adjusted")}
    if len(set(domain))<2:
        return {"insufficient_overlap":True}
    for held in sorted(set(domain)):
        tr,te=domain!=held,domain==held
        a,b=text[tr],text[te]
        vec=TfidfVectorizer(analyzer="char",ngram_range=(3,5),max_features=6000,lowercase=False)
        u=vec.fit_transform(a)
        v=vec.transform(b)
        sc=StandardScaler().fit(design(a))
        for k,x,z in (("length",sc.transform(design(a)),sc.transform(design(b))),("char",u,v),
                      ("adjusted",*residual(a,b,u,v))):
            model=LogisticRegression(alpha=1.,max_iter=500).fit(x,y[tr],sample_weight=w[tr])
            predictions[k][te]=model.predict(z)
    return dict(rows=len(y),mass=float(w.sum()),groups=len(set(domain)),class_counts=np.bincount(y).tolist(),
                weighted_mean_length=[float(np.average([len(t) for t in text[y==i]],weights=w[y==i]))
                                      for i in range(len(LABELS))],
                **{k:metric(y,p,w) for k,p in predictions.items()})


def analysis(raw,y,d):
    norm=[normalized(t) for t in raw]
    out={"raw":compare(raw,y,d),"natural":compare(raw,y,d,True),"normalized":compare(norm,y,d)}
    for threshold in [64,128,192]:
        ids=[i for i,t in enumerate(norm) if len(t)>=threshold]
        if len(set(d[i] for i in ids))<2:
            continue
        out[str(threshold)]={str(n):compare([norm[i][:n] for i in ids],[y[i] for i in ids],[d[i] for i in ids])
                             for n in [32,64,96,128,192,None] if n is None or n<=threshold}
    return out


def main():
    audit,raw,eligible,_=snapshot()
    if audit["record_sha256"]!="991ff89332b1e0b34162a24188369f950b4e2f12febc621235a8f9290c63b24f":
        raise ValueError("Pilot 2 changed")
    def panel(items):
        keys=sorted(items)
        return [items[k] for k in keys],[LABELS.index(k[0]) for k in keys],[groups(k[1]) for k in keys]
    with threadpool_limits(1):
        results=analysis(*panel(raw))
        results["all_eos"]=compare(*panel({k:clean(v["content"]) for k,v in eligible.items()}))
    path=ROOT/"reports/pilot3-lengths.json"
    atomic_text(path,json.dumps(results,indent=2))
    print(path)


if __name__=="__main__":
    main()
