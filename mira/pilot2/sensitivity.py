"""Exploratory controls added after collection, before interpreting the paired results."""
import json
from collections import Counter
import numpy as np
from threadpoolctl import threadpool_limits

from .audit import snapshot, groups, normalized
from .collect import CFG, LABELS, PARENTS, ROOT
from .evaluate import paired, transform, char, logit
from .metrics import FAMILIES, scores, contrast
from mira.storage import atomic_text, direct


def equal_training(text):
    """Fix a single matched training pair per parent and model in every arm."""
    outputs={name:{} for name in ("repeat","ordered","interaction")}
    keys=sorted(k for k in text if k[2]=="A" or k[3]==1)
    for domain in FAMILIES:
        train=[k for k in keys if groups(k[1])!=domain and k[3]==1]
        test=[k for k in keys if groups(k[1])==domain and k[3]==1]
        for rep in (False,True):
            # paired() indexes partners in text, independent of the subset of A indices.
            for name,indices,preds in paired(text,train,test,rep):
                for k,value in zip(indices,preds,strict=True):
                    outputs[name][k]=LABELS[value]
    if len(outputs["repeat"])!=len(text)//4:
        raise ValueError("not a balanced grid")
    return {"metrics":{k:scores(v) for k,v in outputs.items()},
            "interaction_minus_repeat":contrast(outputs["interaction"],outputs["repeat"]),
            "ordered_minus_repeat":contrast(outputs["ordered"],outputs["repeat"])}


def position(text):
    results={}
    for loc in ("first","middle","last"):
        view={}
        for k,raw in text.items():
            t=normalized(raw)
            start={"first":0,"middle":(len(t)-32)//2,"last":len(t)-32}[loc]
            view[k]=t[start:start+32]
            if len(view[k])!=32:
                raise ValueError("short text")
        answers={}
        for domain in FAMILIES:
            tr=[k for k in sorted(view) if groups(k[1])!=domain]
            va=[k for k in sorted(view) if groups(k[1])==domain]
            vectorizer=char()
            model=logit().fit(vectorizer.fit_transform([view[k] for k in tr]),
                              [LABELS.index(k[0]) for k in tr])
            pred=model.predict(vectorizer.transform([view[k] for k in va]))
            answers.update({k:LABELS[y] for k,y in zip(va,pred,strict=True)})
        results[loc]=scores(answers)
    return results


def main():
    audit,raw,replies,_=snapshot()
    retained={k:t for k,t in raw.items() if k[1] in audit["strict"]}
    record={"content_sha256":audit["content_sha256"],"exploratory":True}
    with threadpool_limits(limits=1,user_api="blas"):
        for arm in ("full","strict"):
            subset=raw if arm=="full" else retained
            record[arm]=equal_training({k:transform(v,arm) for k,v in subset.items()})
        record["position"]=position(retained)
    record["panel_lengths"]={}
    for model in LABELS:
        texts=[normalized(t) for k,t in retained.items() if k[0]==model]
        record["panel_lengths"][model]=dict(median_original=float(np.median(list(map(len,texts)))),
                                            mean_prefix_words=float(np.mean([len(t[:32].split()) for t in texts])))
    record["strict_exclusions"]=[dict(parent=p,domain=PARENTS[p][0],
        short_counts=dict(Counter(k[0] for k,v in raw.items() if k[1]==p and len(normalized(v))<CFG["width"])))
        for p in audit["dropped_strict"]]
    record["cap_diagnostics"]={}
    from .collect import get,filename
    for p in range(len(PARENTS)):
        first=[get(filename(k,256))["result"] for k in raw if k[1]==p]
        if p not in audit["complete"]:
            first=[get(filename((s,p,v,r),256))["result"] for s in LABELS for v in "AB" for r in (1,2)]
        limits=[row for row in first if row["stop_type"]=="limit"]
        if limits:
            record["cap_diagnostics"][str(p)]=dict(domain=groups(p),limit=len(limits),
                unresolved=20-sum(k[1]==p for k in replies))
    path=direct(ROOT/"runs/pilot2-sensitivity.json")
    atomic_text(path,json.dumps(record,indent=2))
    print(path)


if __name__=="__main__":
    main()
