"""Exploratory ablations only, after freezing primary results. No model selection."""
import json
import re
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_limits
from .lengths import compare as singles, design
from .collect import ROOT,LABELS,direct,atomic_text
from .fit import features,split
from .evidence import read,require
from .stats import score


def probes(rows):
    f=features(rows)
    y,p,k,_=f["keys"].T
    a,b=f["text"]
    lengths=np.array([[len(x),len(z)] for x,z in zip(a,b)])
    text=[v[0] for _,v in sorted(rows.items())]
    exact=[int(key[0]) for key in sorted(rows)]
    panel=[int(key[1]) for key in sorted(rows)]
    require(f["usable"].all(),"analysis defined only on complete grid")
    # Match inside panels. No held-out labels used to weight the training data.
    report={"single_raw":singles(text,exact,panel),"natural_matching":singles(text,exact,panel,True),
            "under_3_chars":sum(len(x)<3 for x in text),
            "over_384_bytes":sum(len(x.encode())>384 for x in text)}
    views={}
    ll=np.c_[design(a),design(b)]
    for fold in range(10):
        tr=np.isin(p,split(fold)[0])
        te=p==fold
        def predict(name,data):
            model=LogisticRegression(alpha=1.,max_iter=500).fit(data[tr],y[tr])
            views.setdefault(name,[]).append(model.decision_function(data[te]).reshape(5,8,5))
        ordered=f["ordered"][1]
        predict("compliance",ordered[:,[2,12]])
        predict("key_hit",ordered[:,[1,11]])
        predict("format_and_parse",ordered[:,[0,2,10,12]])
        predict("cubic_length",StandardScaler().fit(ll[tr]).transform(ll))
        # Project the pair feature matrix on the intercept and both cubic length curves.
        def grams(func):
            vec=TfidfVectorizer(analyzer="char",ngram_range=(3,5),max_features=3000,
                                lowercase=False)
            vec.fit([func(t[i]) for i in np.flatnonzero(tr) for t in [a,b]])
            return np.hstack([vec.transform([func(x) for x in t]).toarray() for t in [a,b]])
        raw=grams(str)
        predict("limited_vocab",raw)
        predict("punctuation_spacing",grams(lambda t:re.sub(r"\w+","w",t)))
        cov=np.c_[np.ones(len(y)),ll]
        proj=(cov@np.linalg.pinv(cov[tr]))@raw[tr]
        predict("text_residual",raw-proj)
        joint=np.c_[raw,f["objective"][1],f["structure"][1]]
        predict("joint_reference",joint)
        predict("joint_residual",joint-cov@(np.linalg.pinv(cov[tr])@joint[tr]))
    report["episodes"]={name:score(np.stack(v).sum(2,keepdims=True)) for name,v in views.items()}
    # Same prompts across models, exact text can yield unavoidable ties.
    collisions={}
    for i,label in enumerate(LABELS):
        cells=[q for q in sorted(rows) if q[0]==i]
        ans=[rows[q][0] for q in cells]
        collisions[label]=dict(short=sum(len(t)<3 for t in ans),
               matches_elsewhere=sum(any(rows[m,*q[1:]][0]==rows[q][0] for m in range(5) if m!=i)
                                     for q in cells),
               median_chars=float(np.median([len(t) for t in ans])))
    report["collisions"]=collisions
    # Compare an alternative numeric parser only as a scoring sensitivity check.
    policies={}
    from .tasks import GRID
    for q,(t,g,*_) in rows.items():
        m,i,j,v=q
        task=GRID[i][j]
        if task["mode"] not in ("number","format","conflict"):
            continue
        vals=policies.setdefault(task["kind"],[[0,0,0],[0,0,0]])[v]
        last=re.search(r"(?<![\w.+-])([+-]?\d{1,12})\s*[.}\x60]*\s*$",t)
        vals[0]+=1
        vals[1]+=g.flags[1]
        vals[2]+=int(bool(last) and int(last[1])==task["targets"][v])
    report["numeric_parsing"]=policies
    return report


if __name__=="__main__":
    rows,audit,_=read()
    with threadpool_limits(1):
        report=probes(rows)
    report["digest"]=audit["digest"]
    atomic_text(ROOT/"reports/pilot3-sensitivity.json",json.dumps(report,indent=2))
    print({k:v["accuracy"] for k,v in report["episodes"].items()})
