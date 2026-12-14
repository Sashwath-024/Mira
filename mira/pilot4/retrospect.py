"""Read-only follow-up on Pilot 3. No policy selection."""
import json
import re
import numpy as np
from scipy.sparse import hstack
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_limits
from mira.pilot3.fit import split,features
from mira.pilot3.stats import score,compare
from mira.pilot3.evidence import read
from .collect import ROOT,atomic_text
from .read import forms,ensure


def study(rows):
    f=features(rows)
    y,p,k=f["keys"].T[:3]
    ensure(f["usable"].all(),"incomplete original")
    def format_only(x):
        return forms(x)["format"]
    transforms=dict(format=format_only,normalized=lambda t:forms(t)["normalized"],
        strip=lambda t:format_only(t.strip()),collapsed=lambda t:forms(t)["collapsed"],
        punctuation=lambda t:forms(t)["punctuation"],
        unfenced=lambda t:format_only(re.sub(r"\x60{3}(?:python|py)?","",t,flags=re.I)),
        boundaries=lambda t:re.sub(r"[^\s]","x",format_only(t)))
    reports={}
    gold=json.loads((ROOT/"reports/pilot3-sensitivity.json").read_text())["episodes"]
    for name,fun in transforms.items():
        a,b=([fun(t) for t in texts] for texts in f["text"])
        logits=[]
        for fold in range(10):
            train=np.isin(p,split(fold)[0])
            vec=TfidfVectorizer(analyzer="char",ngram_range=(3,5),max_features=3000,lowercase=False)
            vec.fit([side[i] for i in np.flatnonzero(train) for side in (a,b)])
            x=hstack([vec.transform(a),vec.transform(b)],format="csr")
            model=LogisticRegression(alpha=1.,max_iter=500).fit(x[train],y[train])
            logits.append(model.decision_function(x[p==fold]).reshape(5,8,5))
        values=np.stack(logits)
        reports[name]=score(values.sum(2,keepdims=True))
        reports[name]["leave_one_out"]=[score((values.sum(2)-values[:,:,j])[:,:,None])["accuracy"] for j in range(8)]
    ensure(reports["format"]["confusion"]==gold["punctuation_spacing"]["confusion"],"replication failed")
    primary=json.loads((ROOT/"reports/pilot3.json").read_text())["policies"]["random"]["methods"]["combined"]["16"]
    return dict(format_minus_primary=compare(reports["format"],primary),views=reports,format_minus_joint_reference=compare(reports["format"],gold["joint_reference"]))


if __name__=="__main__":
    with threadpool_limits(1):
        rows,audit,_=read()
        result=study(rows)
    result["digest"]=audit["digest"]
    atomic_text(ROOT/"reports/pilot4-retrospect.json",json.dumps(result,indent=2))
    print({k:(v["accuracy"],v["leave_one_out"]) for k,v in result["views"].items()})
    print(result["format_minus_joint_reference"])
