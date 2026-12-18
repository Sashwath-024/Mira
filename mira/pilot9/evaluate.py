"""Fixed verifier ranking and rejection comparison at equal query budgets."""
import re,json,hashlib
from collections import Counter
import numpy as np
from threadpoolctl import threadpool_limits
from mira.pilot8.audit import IDENTITY
from mira.pilot8.model import library,verified_index,infer,load,standard
from mira.pilot8.evaluate import REPORT,stats,cutoff,signflip
from mira.pilot2.assets import check
from mira.pilot7.collect import weight,SIX,SHARDS
from mira.pilot8.collect import digest
from .collect import (OUT,ROOT,ALL,PS,design,direct,file,save,ensure,key,chat,valid,CAP,STORE)

MASK=re.compile(IDENTITY.pattern+r"|\b(?:sailor2?|phi(?:-?3(?:\.5)?)?|microsoft|sea ai lab)\b",re.I)


def read():
    ensure(file(OUT/"lock.json")==design(),"lock")
    hashes={"lock.json":digest(OUT/"lock.json")}
    sessions={}
    counts={}
    queries=np.empty((32,12,8),object)
    check(SIX/SHARDS[1]["file"],SHARDS[1]["sha256"])
    for m,src in enumerate(ALL):
        check(weight(m) if m<10 else direct(STORE/src["file"]),src["sha256"])
        path=direct(OUT/f"identity-{m}.json")
        meta=file(path)
        ensure(meta["source"]==src and meta["build"]=="b13171-88405c1af" and meta["template"],"identity")
        hashes[path.name]=digest(path)
        c=counts[src["label"]]=Counter()
        for i,p in enumerate(PS):
            path=direct(OUT/f"{m}-{p}.json")
            a=file(path)
            ensure((a["m"],a["p"])==(m,p) and len(a["rows"])==8 and sessions.setdefault(a["session"],m)==m,"role")
            hashes[path.name]=digest(path)
            for k,v in enumerate(a["rows"]):
                ok=valid(v,chat(p,k),key(p,k,4),.8,CAP)
                queries[i,m,k]=MASK.sub("[redacted]",v["text"]) if ok else ""
                c.update(valid=int(ok),tokens=v["input"]+v["output"],masked=int(bool(MASK.search(v["text"]))))
                c[v["stop"]]+=1
    ensure(set(hashes)=={p.name for p in OUT.iterdir()} and len(hashes)==397,"grid")
    save(ROOT/"data/pilot9-index.json",hashes)
    return queries,dict(dataset=hashlib.sha256(json.dumps(hashes,sort_keys=True).encode()).hexdigest(),
        counts=counts,sessions=len(sessions),failed=[k for k,v in counts.items() if v["valid"]<244])


def rules(values):
    z,sim,n=values
    best=np.sort(z["full"],axis=-1)
    return dict(similarity=sim,verifier=best[:,:,-1]/n.clip(min=1),
                margin=(best[:,:,-1]-best[:,:,-2])/n.clip(min=1))


def compare(base,new,row,quality):
    diff=base[:,10:].astype(int)-new[:,10:].astype(int)
    d=diff.sum(1)
    ci=np.quantile(d[np.random.default_rng(92133).integers(32,size=(10000,32))].mean(1)/2,[.025,.975])
    p=signflip(d)
    a,b=[row[k]["selective"] for k in ("similarity","verifier")]
    tests=dict(quality=quality,positive=ci[0]>0,significant=p<.05,gain=diff.mean()>=.1,
        no_regression=diff.sum(0).min()>=0,coverage=b["accepted"]>=272,comparable=abs(b["accepted"]-a["accepted"])<=16,
        protected=min(b["by_source"])>=.65,correct=b["correct"]>=a["correct"]-6,
        operational=max(row["verifier"]["stress"])<=3)
    return dict(delta=float(diff.mean()),panels=d.tolist(),interval=ci.tolist(),p=p,
                gates={k:bool(v) for k,v in tests.items()},passed=all(tests.values()),
                replication=all(v for k,v in tests.items() if k!="operational"))


def run():
    r=file(REPORT)
    prior=file(ROOT/"reports/pilot8-quality.json")
    ensure(prior["sha256"]==r["dataset"] and prior["bank"]==r["bank"],"prior data drift")
    path=direct(ROOT/"runs"/next(iter(r["runs"]))/"model.npz")
    ensure(digest(path)==r["files"]["model.npz"],"model")
    with np.load(path,allow_pickle=False) as f:
        model=dict(f)
    calibration=infer(model,load("cal"))
    cuts={n:{k:cutoff(x,v[2]) for k,x in rules(v).items()} for n,v in calibration.items()}
    q,result=read()
    h=verified_index()
    refs=np.stack([library(h,p) for p in PS])
    cases=infer(model,(PS,refs,q))
    arrays={}
    result.update(budgets={},labels=[s["label"] for s in ALL])
    for n,(z,sim,count) in cases.items():
        row=result["budgets"][str(n)]={}
        flags={}
        for k,x in rules(cases[n]).items():
            cut=cuts[n][k]
            if k=="similarity":
                ensure(abs(cut-r["budgets"][str(n)]["cut"])<1e-9,"cal drift")
            take=flags[k]=(x>=cut)&(count>0)&(sim>=0)
            v=stats(z["full"].argmax(-1),count,take)
            v.update(stress=take[:,10:].sum(0).tolist(),cut=cut,
                cal_accepted=int(((rules(calibration[n])[k]>=cut)&(calibration[n][2]>0)).sum()))
            row[k]=v
            arrays[f"{n}-{k}"]=take
        blend=standard(z["full"])+.25*standard(z["cosine"])
        row["blend"]=stats(blend.argmax(-1),count,flags["verifier"])
        arrays[f"{n}-pred"]=z["full"].argmax(-1)
        arrays[f"{n}-count"]=count
        if n==8:
            result["primary"]=compare(flags["similarity"],flags["verifier"],row,not result["failed"])
    return result,arrays


if __name__=="__main__":
    with threadpool_limits(limits=1):
        result,arrays=run()
        again,repeat=run()
    ensure(again==result and all(np.array_equal(a,repeat[k]) for k,a in arrays.items()),"replay")
    save(ROOT/"data/pilot9-decisions.json",{k:v.tolist() for k,v in arrays.items()})
    result["decisions"]=digest(ROOT/"data/pilot9-decisions.json")
    save(ROOT/"reports/pilot9.json",result)
    print(result["primary"])
