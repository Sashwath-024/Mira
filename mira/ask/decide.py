"""Ask mode: exact version, short list, company or unknown from one to three number lists.

    python -m mira.ask.decide tune  dubias/data/unified_reference.jsonl   choose and store the cut-offs
    python -m mira.ask.decide build dubias/data/unified_reference.jsonl   fit on every reference reply
    python -m mira.ask.decide name  lists.txt                             one list per line
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
import json,sys
from collections import Counter,defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from . import screen973 as q

HERE=Path(__file__).parent;CUTS=HERE/"cuts974.json";MODEL=HERE/"model974.json"
MOST=3  # longest short list that is still worth showing
SWE="kimi-k3-swe"  # from study 979: SWE-2.1, which its makers trained on Kimi K3; stands for Kimi K3 with thinking on
LISTED={q.TWINS.get(m,m) for m in q.TARGETS}|{SWE}

def join(names,score):
    """GPT-6 Astra and GPT-6.1 Sol are one answer; keep the better score."""
    d={}
    for n,s in zip(names,score):n=q.TWINS.get(str(n),str(n));d[n]=max(d.get(n,-1e9),float(s))
    return d

def answer(score,gap,margin,rival=0):
    """score: model -> mean score over the lists. Returns (kind, names or company)."""
    listed=max(v for m,v in score.items() if m in LISTED);other=max((v for m,v in score.items() if m not in LISTED),default=-1e9)
    close=sorted((m for m in score if m in LISTED and score[m]>=listed-gap),key=lambda m:-score[m])
    first=q.company(max(score,key=score.get));lead=max(score.values())-max(v for m,v in score.items() if q.company(m)!=first)
    if listed-other>=margin and len({q.company(m) for m in close})==1:
        if len(close)==1:return "exact",close
        if len(close)<=MOST:return "short list",close
    if first in q.OURS and lead>=rival:return "company",[first]
    return "unknown",[]

def right(kind,names,truth):
    truth=q.TWINS.get(truth,truth)
    return q.company(truth) in names if kind=="company" else truth in names or (truth=="kimi-k3" and SWE in names)

def work(job):
    """Score one prompt setting with a quarter of the unlisted models absent from training."""
    env,g=job;X,m,e,c,_=q.DATA;t=np.isin(m,q.TARGETS)
    held=np.array([a not in q.TARGETS and q.fold(a if q.company(a) in q.OURS else q.company(a))==g for a in m])
    tr=(e!=env)&~held;te=np.flatnonzero((e==env)&(held|t));names,f=q.fit(X[tr],m[tr]);s=np.zeros((len(m),len(names)));s[te]=f(X[te]);out=[]
    for k in (1,2,3):
        for y,ix in q.groups(m,e,c,te,k):out.append((k,y,join(names,s[ix].mean(0))))
    return out

def tally(rows,gap,margin,rival=0):
    r=defaultdict(Counter)
    for y,s in rows:
        kind,names=answer(s,gap,margin,rival);who="listed" if y in q.TARGETS else "older" if q.company(y) in q.OURS else "other company"
        r[who][kind+(" right" if right(kind,names,y) else " wrong") if kind!="unknown" else kind]+=1
    return r

def rates(r):
    a=r["listed"];n=sum(a.values());ex,sl=a["exact right"]+a["exact wrong"],a["short list right"]+a["short list wrong"]
    b=r["older"]+r["other company"];named=b["exact wrong"]+b["short list wrong"]
    return dict(exact_precision=a["exact right"]/max(ex,1),short_precision=a["short list right"]/max(sl,1),named=(a["exact right"]+a["short list right"])/n,exact=a["exact right"]/n,outsiders_named=named/max(sum(b.values()),1),
        company_wrong=r["other company"]["company wrong"]/max(sum(r["other company"].values()),1))

# Exact answers right, short lists right, unlisted models given a listed name, other companies given a listed company.
# A first try asked for 97% and 98% with three lists. That gave fewer names than two lists do, so three now share the aims of two.
AIMS={1:(.92,.95,.10,.08),2:(.95,.97,.05,.05),3:(.95,.97,.03,.03)}
def choose(job):
    k,rows=job;aim=AIMS[k];best=None
    for gap in range(0,25,2):
        for margin in range(0,31,2):
            v=rates(tally(rows,gap,margin));ok=v["exact_precision"]>=aim[0] and v["short_precision"]>=aim[1] and v["outsiders_named"]<=aim[2]
            # Most listed replies named, exact ones counting double.
            if ok and (best is None or v["named"]+v["exact"]>best[0]):best=(v["named"]+v["exact"],gap,margin)
    assert best,f"no cut-off meets the aims for {k}"
    _,gap,margin=best;rival=next(x for x in range(0,61,2) if rates(tally(rows,gap,margin,x))["company_wrong"]<=aim[3]);r=tally(rows,gap,margin,rival)
    return k,dict(gap=gap,margin=margin,rival=rival,rates={a:round(b,3) for a,b in rates(r).items()},counts={a:dict(sorted(b.items())) for a,b in r.items()})

def tune(path):
    q.init(path);envs=sorted(set(q.DATA[2]));jobs=[(v,g) for v in envs for g in range(4)]
    with ProcessPoolExecutor(4,initializer=q.init,initargs=(path,)) as pool:
        R=[r for v in pool.map(work,jobs) for r in v];out=dict(pool.map(choose,[(k,[(y,s) for kk,y,s in R if kk==k]) for k in AIMS]))
    CUTS.write_text(json.dumps(out,indent=1)+"\n");print(json.dumps(out))

def build(path):
    """Linear weights on raw features, small enough for a web page."""
    q.init(path);X,m,_,_,_=q.DATA;names,f=q.fit(X,m);d=X.shape[1]
    b=f(np.zeros((1,d)))[0];W=f(np.eye(d))-b
    assert np.allclose(X[:50]@W+b,f(X[:50]))
    MODEL.write_text(json.dumps(dict(source="Dubias reference data, MIT licence, commit 567fb2bf8c38",models=[str(n) for n in names],bias=np.round(b,4).tolist(),weights=np.round(W,3).tolist()),separators=(",",":")))
    print(MODEL.stat().st_size,"bytes",len(names),"models")

def machine(lists):
    """True when the lists look like a random number generator. Added after the 974 test, see the report."""
    r=np.median([1-len(set(a))/len(a) for a in lists]);z=np.median([np.corrcoef(a[:-1],a[1:])[0,1] for a in lists])
    return bool(z>-.17 and (r>=.27 or r<=.005))

def name(texts):
    p=json.loads(MODEL.read_text());cuts=json.loads(CUTS.read_text())
    lists=[a for a in (q.numbers(t)[:300] for t in texts) if len(a)>=165]
    if not lists:return "too short",[],{}
    if machine(lists):return "random",[],{}
    s=join(p["models"],(np.array([q.features(a) for a in lists])@np.array(p["weights"])+p["bias"]).mean(0));c=cuts[str(min(len(lists),3))]
    return *answer(s,c["gap"],c["margin"],c["rival"]),s

if __name__=="__main__":
    if sys.argv[1]=="name":
        with open(sys.argv[2],encoding="utf-8") as f:k,n,s=name([l for l in f if l.strip() and l[0]!="#"])
        print(k,n,sorted(((round(v-max(s.values()),1),m) for m,v in s.items()),reverse=True)[:6])
    else:dict(tune=tune,build=build)[sys.argv[1]](sys.argv[2])
