"""Development-only comparisons. Each decision sees one masked answer."""
from collections import Counter,defaultdict
import numpy as np
from scipy.stats import rankdata
from threadpoolctl import threadpool_limits
from sklearn.linear_model import LogisticRegression
from . import exact as ex,screen
from .expand import DEST,NEW
from .rise import ROOT,file,save,h,json,ensure,digest,rows,OUT,TARGETS,direct
from mira.current.data import Row,family

ART=ex.RUN/"transfer932.npz"
META=ROOT/"reports/transfer-model.json"
RESULT=ROOT/"reports/transfer-results.json"

def panels():
    data=file(DEST/"answers.json")
    ensure(h(json.dumps(data))==file(ROOT/"reports/transfer-input.json")["projection"],"projection")
    train,test=ex.collect()
    extra=defaultdict(list)
    for t,k,m,s in data:
        r=Row(t,k,t,m,ex.canonical(s))
        if t=="work":train.setdefault(t,[]).append(r)
        elif t=="yes":test[t].append(r)
        else:extra[t].append(r)
    for t,k,m,s,_ in rows():
        if m in OUT:extra[t].append(Row(t,k,t,m,ex.canonical(s)))
    protected={ex.token(r.text) for a in [*test.values(),*(extra[t] for t in ex.HOLD)] for r in a if r.text}
    counts={}
    for name,a in train.items():
        train[name]=[r for r in a if r.text and ex.token(r.text) not in protected]
        counts[name]=len(train[name])
    return train,test,extra,counts

def model(train,counts):
    key=h(json.dumps(train))
    if not META.exists():
        ensure(not ART.exists(),"untracked fit")
        stats=ex.fit(train,ART)
        save(META,dict(sha=digest(ART),inputs=key,counts=counts,stats=stats))
    meta=file(META)
    ensure(meta["inputs"]==key,"fit data")
    return ex.Unified(meta,ART)

def ranks(u):
    return (rankdata(u,axis=1)-1)/(u.shape[1]-1)

def neighbors(train,model,ts):
    rank=np.zeros((len(ts),20))
    best=np.zeros_like(rank)
    for a in train.values():
        by=defaultdict(list)
        for r in a:by[TARGETS.index(r.model)].append(r)
        ids=sorted(by)
        n=min(map(len,by.values()))
        ref=[r.text for j in ids for r in sorted(by[j],key=lambda r:h("932"+r.group))[:n]]
        for vec,_ in model.parts.values():
            mat=vec.transform(ref)
            for i in range(0,len(ts),96):
                z=(vec.transform(ts[i:i+96])@mat.T).toarray().reshape(-1,len(ids),n).max(2)
                rank[i:i+len(z),ids]+=ranks(z)-.5
                best[i:i+len(z),ids]=np.maximum(best[i:i+len(z),ids],z)
    return rank/(2*len(train))+.5,best

def paired(groups,delta):
    keys=sorted(set(groups))
    values=np.array([delta[np.array(groups)==k].mean() for k in keys])
    res=np.random.default_rng(932).choice(values,(5000,len(keys))).mean(1)
    return np.quantile(res,[.025,.975]).tolist()

def identify(train,test,candidate):
    a=sum(test.values(),[])
    ts=[r.text for r in a]
    scores=dict(previous=ex.Unified().scores(ts)["mean"],expanded=candidate.scores(ts)["mean"])
    scores["rank"],scores["nearest"]=neighbors(train,candidate,ts)
    out={}
    start=0
    for name,b in test.items():
        ok=np.array([bool(r.text) for r in b])
        y=np.array([TARGETS.index(r.model) for r in b])
        hits={}
        entry=out[name]=dict(n=len(b),valid=int(ok.sum()),groups=len({r.group for r in b}))
        for method,z in scores.items():
            pred=z[start:start+len(b)].argmax(1)
            hit=hits[method]=((pred==y)&ok).astype(int)
            entry[method]=dict(correct=int(hit.sum()),predicted=Counter(TARGETS[p] for p in pred[ok]),
                    by={TARGETS[j]:[int((y==j).sum()),int(hit[y==j].sum())] for j in np.unique(y)})
        if name=="forms":
            entry["paired95"]=paired([r.group for r in b],hits["expanded"]-hits["previous"])
        start+=len(b)
        print(name,len(b),[entry[m]["correct"] for m in scores],flush=True)
    return out

if __name__=="__main__":
    with threadpool_limits(1):
        train,test,extra,counts=panels()
        print(counts,flush=True)
        candidate=model(train,counts)
        result=identify(train,test,candidate)
        if RESULT.exists():ensure(file(RESULT)==result,"replay")
        else:save(RESULT,result)
