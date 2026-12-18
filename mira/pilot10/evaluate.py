"""Prespecified comparisons on independent draws, with common slot costs."""
from collections import Counter
import hashlib,json
import numpy as np
from scipy.special import softmax
from threadpoolctl import threadpool_limits
from mira.pilot8.model import center,features,load,library,verified_index
from mira.pilot8.evaluate import stats,cutoff,signflip,REPORT
from mira.pilot9.evaluate import MASK
from mira.pilot7.collect import weight,check,SIX,SHARDS
from .collect import (ROOT,OUT,NINE,PS,ALL,STORE,CAP,valid,chat,key,save,file,ensure,design,digest,direct)
from .rank import slot,RANK

RESULT=ROOT/"reports/pilot10.json"
BUDGETS=(1,2,3,4,8)


def model():
    r=file(REPORT)
    ensure(file(ROOT/"reports/pilot8-quality.json")["sha256"]==r["dataset"],"reference index")
    path=direct(ROOT/"runs"/next(iter(r["runs"]))/"model.npz")
    ensure(digest(path)==r["files"]["model.npz"],"model")
    with np.load(path,allow_pickle=False) as f:
        return dict(f)


def scores(a,m):
    return center((a["full"]-m["full_mean"])/m["full_scale"]@m["full_w"]+m["full_b"],a["ok"])


def audit():
    ensure(file(OUT/"lock.json")==design(),"lock")
    files={"lock.json":digest(OUT/"lock.json")}
    q=np.empty((32,12,8),object)
    costs=np.empty(q.shape,int)
    sessions={}
    counts={}
    check(SIX/SHARDS[1]["file"],SHARDS[1]["sha256"])
    ensure(len({key(p,k,r) for p in PS for k in range(8) for r in range(6)})==1536,"seed collision")
    for m,src in enumerate(ALL):
        check(weight(m) if m<10 else direct(STORE/src["file"]),src["sha256"])
        f=direct(OUT/f"identity-{m}.json")
        ensure(file(f)==file(NINE/f.name) and file(f)["source"]==src,"identity")
        files[f.name]=digest(f)
        c=counts[src["label"]]=Counter()
        for i,p in enumerate(PS):
            f=direct(OUT/f"{m}-{p}.json")
            a=file(f)
            ensure((a["m"],a["p"])==(m,p) and len(a["rows"])==8 and sessions.setdefault(a["session"],m)==m,"role")
            files[f.name]=digest(f)
            for k,row in enumerate(a["rows"]):
                ok=valid(row,chat(p,k),key(p,k,5),.7,CAP)
                q[i,m,k]=MASK.sub("[redacted]",row["text"]) if ok else ""
                costs[i,m,k]=row["input"]+row["output"]
                c.update(valid=int(ok),tokens=int(costs[i,m,k]),masked=int(bool(MASK.search(row["text"]))))
                c[row["stop"]]+=1
    ensure(set(files)=={f.name for f in OUT.iterdir()} and len(files)==397,"grid")
    save(ROOT/"data/pilot10-index.json",files)
    return q,costs,dict(dataset=hashlib.sha256(json.dumps(files,sort_keys=True).encode()).hexdigest(),
        counts=counts,failed=[k for k,v in counts.items() if v["valid"]<244],sessions=len(sessions))


def route(types,policy,rank,get):
    used=[]
    total=np.zeros(10)
    pair=np.array(rank["pair"])
    for step in range(8):
        if policy=="shuffled":
            k=step
        elif policy=="ranked" or step==0:
            k=int(np.where(types==rank["order"][step])[0][0])
        else:
            p=softmax(total)
            value=(pair@p@p)[types]
            value[used]=-np.inf
            k=int(value.argmax())
        used.append(k)
        total+=get(k)
    ensure(len(set(used))==8,"order")
    return used


def replay(data,m):
    panels,refs,q=data
    z=scores(features(*data),m)
    rank=file(RANK)
    out={}
    for policy in ("shuffled","ranked","adaptive"):
        order=np.array([[route(slot(p),policy,rank,lambda k:z[i,j,k]) for j in range(q.shape[1])]
                        for i,p in enumerate(panels)])
        for n in BUDGETS:
            take=order.argsort(-1)<n
            total=(z*take[...,None]).sum(2)
            count=(take&(q!="")).sum(2)
            out[policy,n]=(total.argmax(-1),total.max(-1)/count.clip(min=1),count,take)
    for policy in ("ranked","adaptive"):
        for a,b in zip(out[policy,8],out["shuffled",8]):
            np.testing.assert_array_equal(a,b)
    return out


def evaluate(q,cost,result):
    m=model()
    cal=replay(load("cal"),m)
    cuts={k:cutoff(v[1],v[2]) for k,v in cal.items()}
    h=verified_index()
    test=replay((PS,np.stack([library(h,p) for p in PS]),q),m)
    result["budgets"]={}
    decisions={}
    for (name,n),(pred,score,count,used) in test.items():
        cut=cuts[name,n]
        take=(score>=cut)&(count>0)
        row=stats(pred,count,take)
        _,cv,cc,_=cal[name,n]
        row.update(cut=cut,cal_accepted=int(((cv>=cut)&(cc>0)).sum()),cal_possible=bool((cc>0).sum()>=109),
                   stress=take[:,10:].sum(0).tolist(),tokens=float((cost*used)[:,:10].sum(2).mean()),
                   empty=int((count==0).sum()))
        result["budgets"].setdefault(str(n),{})[name]=row
        decisions[f"{name}-{n}"]=dict(pred=pred.tolist(),accepted=take.tolist(),used=used.tolist(),count=count.tolist())
    x,y=[result["budgets"]["4"][k] for k in ("ranked","shuffled")]
    d=np.array(x["panels"])-y["panels"]
    ci=np.quantile(d[np.random.default_rng(102943).integers(32,size=(10000,32))].mean(1)/10,[.025,.975])
    p=signflip(d)
    gates=dict(quality=not result["failed"] and result["sessions"]==12,calibration=x["cal_possible"] and y["cal_possible"],
        gain=d.sum()>=16,positive=ci[0]>0,significant=p<.05,
        protected=min(np.array(x["recall"])-y["recall"])>=-2/32,coverage=x["selective"]["accepted"]>=272,
        stress=sum(x["stress"])<=sum(y["stress"])+3,cost=x["tokens"]<=1.10*y["tokens"])
    result["primary"]=dict(delta=float(d.sum()/320),interval=ci.tolist(),p=p,panels=d.tolist(),
        gates={k:bool(v) for k,v in gates.items()},passed=all(gates.values()))
    return decisions


if __name__=="__main__":
    q,cost,base=audit()
    result=dict(base)
    again=dict(base)
    with threadpool_limits(limits=1):
        d=evaluate(q,cost,result)
        ensure(d==evaluate(q,cost,again) and result==again,"replay")
    save(ROOT/"data/pilot10-decisions.json",d)
    result["decisions"]=digest(ROOT/"data/pilot10-decisions.json")
    save(RESULT,result)
    print(result["primary"])
