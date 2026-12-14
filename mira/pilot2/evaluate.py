"""Locked pilot-only evaluation. Reads the verified development grid, never external test files."""
import json
import platform
import re
import subprocess
import time
from collections import defaultdict
from importlib.metadata import version

import numpy as np
import torch
from scipy.sparse import hstack
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

from mira.plan import ROOT
from mira.storage import atomic_text, direct
from .assets import digest
from .audit import groups, normalized, snapshot
from .collect import CFG, LABELS, PARENTS, utc
from .metrics import FAMILIES, contrast, scores
from .network import classify

WIDTH=CFG["width"]


def char():
    return TfidfVectorizer(analyzer="char",ngram_range=(3,5),lowercase=False)


def logit():
    return LogisticRegression(alpha=1.,max_iter=500)


def transform(text,arm):
    if arm=="retained":
        return normalized(text)
    if arm=="strict":
        t=normalized(text)[:WIDTH]
        if len(t)!=WIDTH:
            raise ValueError("Strict panel short answer")
        return t
    return text


def formatted(t):
    return re.sub(r"[\w]+","w", t, flags=re.UNICODE)


def controls(train,test,labels):
    yield "majority",np.full(len(test),np.bincount(labels).argmax())
    tx=np.array([[len(t)] for t in train])
    vx=np.array([[len(t)] for t in test])
    yield "length",make_pipeline(StandardScaler(),logit()).fit(tx,labels).predict(vx)
    word=TfidfVectorizer(ngram_range=(1,2),token_pattern=r"(?u)\b\w+\b")
    for name,vec,func in [
            ("char",char(),str), ("word",word,str), ("format",char(),formatted),
            ("normalized",char(),normalized),
            ("alnum",char(),lambda t:re.sub("[^a-z0-9]","",normalized(t)))]:
        model=make_pipeline(vec,logit())
        yield name,model.fit([func(t) for t in train],labels).predict([func(t) for t in test])


def paired(text,tr,va,repeat):
    def partner(k):
        m,p,_,r=k
        return (m,p,"A",2) if repeat else (m,p,"B",r)

    left=[k for k in tr if k[2]=="A" and (not repeat or k[3]==1)]
    right=[k for k in va if k[2]=="A" and (not repeat or k[3]==1)]
    vec=char().fit([text[j] for i in left for j in (i,partner(i))])
    labels=[LABELS.index(k[0]) for k in left]

    def features(keys):
        a=vec.transform([text[k] for k in keys])
        b=vec.transform([text[partner(k)] for k in keys])
        ordered=hstack([a,b],format="csr")
        return ordered,hstack([ordered,abs(a-b),a.multiply(b)],format="csr")
    training=features(left)
    validation=features(right)
    names=("repeat",) if repeat else ("ordered","interaction")
    for index,name in enumerate(names):
        yield name,right,logit().fit(training[index],labels).predict(validation[index])


def experiment(text,arm,directory):
    keys=sorted(text)
    predictions=defaultdict(dict)
    overlap=set()
    for fold,domain in enumerate(FAMILIES):
        tr=[k for k in keys if groups(k[1])!=domain]
        va=[k for k in keys if groups(k[1])==domain]
        if not va:
            continue
        known={normalized(text[k]) for k in tr}
        overlap.update(k for k in va if normalized(text[k]) in known)
        train=[text[k] for k in tr]
        test=[text[k] for k in va]
        labels=[LABELS.index(k[0]) for k in tr]

        def add(name,indices,values):
            for k,i in zip(indices,values,strict=True):
                if k in predictions[name]:
                    raise ValueError("Repeated assessment")
                predictions[name][k]=LABELS[i]

        for name,values in controls(train,test,labels):
            add(name,va,values)
        for repeat in [False,True]:
            for name,index,values in paired(text,tr,va,repeat):
                add(name,index,values)
        for seed in CFG["seeds"]:
            for mask in ([True,False] if arm=="full" else [True]):
                name=("masked" if mask else "padded")+f"-{seed}"
                path=directory/f"{arm}-{fold}-{name}.safetensors"
                pred=classify(train,test,labels,seed,mask,
                              WIDTH if arm=="strict" else CFG["cnn"]["limit"],path)
                add(name,va,pred)
        print(arm,domain,"held out",len(va),flush=True)
    predictions["single_A"]={k:v for k,v in predictions["char"].items() if k[2]=="A"}
    outputs={}
    for name,preds in predictions.items():
        pair=name in ("ordered","interaction","repeat")
        divisor=4 if name=="repeat" else 2 if pair or name=="single_A" else 1
        if len(preds)*divisor!=len(keys):
            raise ValueError("Incomplete predictions")
        outputs[name]=scores(preds)
        if name in ("ordered","interaction"):
            outputs[name]["draws"]=[scores({k:v for k,v in preds.items() if k[3]==i}) for i in (1,2)]
        if pair or name in ("length","char","word"):
            outputs[name]["by_intervention"]=[scores({k:v for k,v in preds.items()
                                          if PARENTS[k[1]][2]==c}) for c in (0,1)]
        def clean_key(k):
            if k in overlap:
                return False
            if not pair:
                return True
            return (k[0],k[1],"A" if name=="repeat" else "B",2 if name=="repeat" else k[3]) not in overlap
        subset={k:v for k,v in preds.items() if clean_key(k)}
        outputs[name]["no_overlap"]={"n":len(subset),"correct":sum(k[0]==v for k,v in subset.items())}
    delta=contrast(predictions["interaction"],predictions["ordered"])
    means={}
    for method in ("masked","padded"):
        names=[f"{method}-{seed}" for seed in CFG["seeds"]]
        if names[0] in outputs:
            means[method]={metric:float(np.mean([outputs[n][metric] for n in names]))
                           for metric in ("accuracy","macro_f1")}
    atomic_text(directory/(arm+".json"),json.dumps({n:[[*k,v] for k,v in sorted(p.items())]
                                                 for n,p in predictions.items()}))
    return dict(metrics=outputs,contrast=delta,seed_means=means,overlap_rows=len(overlap))


def costs(replies,parents):
    result={}
    for variant in "AB":
        for rep in (1,2):
            selected=[v for (_,p,t,r),v in replies.items() if p in parents and t==variant and r==rep]
            result[variant+str(rep)]={name:sum(v[name] for v in selected)
                                      for name in ("tokens_predicted","tokens_evaluated")}
    return result


def main():
    torch.set_num_threads(4)
    torch.use_deterministic_algorithms(True)
    audit,raw,replies,files=snapshot()
    directory=direct(ROOT/"runs"/f"pilot2-{time.time_ns()}")
    directory.mkdir(parents=True)
    report={"start":utc(),"audit":audit,"labels":LABELS,"seeds":CFG["seeds"],
            "revision":subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
            "versions":{k:version(k) for k in ("torch","scikit-learn","numpy","scipy","safetensors")},
            "python":platform.python_version(),"arms":{},"status":"started"}
    atomic_text(directory/"files.json",json.dumps(files,sort_keys=True))
    def save():
        atomic_text(directory/"report.json",json.dumps(report,indent=2))
    save()
    try:
        with threadpool_limits(limits=1,user_api="blas"):
            for arm in ("full","retained","strict"):
                parents=audit["complete" if arm=="full" else "strict"]
                if len(set(map(groups,parents)))<2:
                    continue
                text={k:transform(t,arm) for k,t in raw.items() if k[1] in parents}
                result=experiment(text,arm,directory)
                result["tokens"]=costs(replies,parents)
                result["length_range"]=[min(map(len,text.values())),max(map(len,text.values()))]
                report["arms"][arm]=result
                save()
        report["hashes"]={p.name:digest(p) for p in sorted(directory.iterdir()) if p.name!="report.json"}
        report["status"]="complete"
    except Exception as exc:
        report.update(status="failed",error=type(exc).__name__)
        raise
    finally:
        report.update(end=utc())
        save()
    print(directory)


if __name__=="__main__":
    main()
