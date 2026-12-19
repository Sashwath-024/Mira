"""Replay the locked second-day comparison. No threshold changes."""
from collections import Counter
import json,hashlib
import numpy as np
from threadpoolctl import threadpool_limits
from .repeat import DEST,design,PS,ALL,oss,qwen,ROOT,file,digest,ensure,save,direct,key,chat,CAP
from .evaluate import evaluate,valid,MASK,RESULT
from .quick import Quick


def run():
    ensure(file(DEST/"lock.json")==design(),"repeat lock")
    hashes={"lock.json":digest(DEST/"lock.json")}
    q=np.empty((32,12,8),object)
    cost=np.zeros(q.shape,int)
    extra={}
    counts={}
    sessions={}
    modules=[oss,qwen]
    names=[s["label"] for s in ALL]+[m.SRC["label"] for m in modules]
    ensure(len({key(p,k,r) for p in PS for k in range(8) for r in range(7)})==1792,"seed")
    for m,name in enumerate(names):
        c=counts[name]=Counter()
        for i,p in enumerate(PS if m<12 else oss.PANELS):
            f=direct(DEST/f"{m}-{p}.json")
            hashes[f.name]=digest(f)
            a=file(f)
            ensure((a["m"],a["p"])==(m,p) and sessions.setdefault(a["session"],m)==m,"role")
            answers=[]
            for k,v in zip(range(8) if m<12 else oss.slots(p),a["rows"],strict=True):
                ok=valid(v,chat(p,k),key(p,k,6),.7,CAP)
                c.update(valid=int(ok),tokens=v["input"]+v["output"])
                c[v["stop"]]+=1
                t=v["text"] if ok else ""
                if m<12:
                    q[i,m,k]=MASK.sub("[redacted]",t)
                    cost[i,m,k]=v["input"]+v["output"]
                else:
                    answers.append(t)
            if answers:
                extra[p,m]=answers
    ensure(set(hashes)=={x.name for x in DEST.iterdir()} and len(hashes)==417,"membership")
    save(ROOT/"data/pilot10-day2-index.json",hashes)
    base=dict(dataset=hashlib.sha256(json.dumps(hashes,sort_keys=True).encode()).hexdigest(),
              counts=counts,sessions=len(set(s for s,m in sessions.items() if m<12)),
              failed=[n for n in names[:12] if counts[n]["valid"]<244])
    r=dict(base)
    b=dict(base)
    decisions=evaluate(q,cost,r)
    ensure(evaluate(q,cost,b)==decisions and b==r,"replay")
    old=file(RESULT)
    for n,g in r["budgets"].items():
        for k,a in g.items():
            ensure(a["cut"]==old["budgets"][n][k]["cut"],"threshold drift")
    save(ROOT/"data/pilot10-day2-decisions.json",decisions)
    matrices=[]
    from .expand import clean,compare,GRID,scores
    for i,p in enumerate(oss.PANELS):
        app=Quick(p,True)
        qs=[list(q[i,j,app.order]) for j in range(10)]+[extra[p,12],extra[p,13]]+[list(q[i,j,app.order]) for j in (10,11)]
        x=np.array([[clean(t) for t in row] for row in qs],object)
        z=np.stack([scores(compare(app.bank[:,:,j],x[:,j],GRID[p][k]),app.model) for j,k in enumerate(app.order)])
        pred=np.where((x!="").any(1),z.sum(0).argmax(1),12)
        matrices.append(np.eye(13,dtype=int)[pred])
    matrix=sum(matrices)
    r["expanded"]=dict(sessions=len(sessions)-base["sessions"],passed=all(counts[n]["valid"]>=61 for n in names[12:]),
        labels=app.labels,correct=int(matrix[:12].trace()),original=int(matrix[:10].trace()),
        by_source=matrix.diagonal()[:12].tolist(),confusion=matrix.tolist())
    save(ROOT/"reports/pilot10-repeat.json",r)
    print(r["primary"],r["expanded"]["by_source"])


if __name__=="__main__":
    with threadpool_limits(limits=1):
        run()
