"""Replay a frozen, single-answer model on prior controlled development tasks."""
from . import evaluate944 as ev, fingerprint944 as net
from .intake944 import ex, features, ROOT, file, digest, save, ensure, np, work, threadpool_limits

REPORT=ROOT/"reports/structured946.json"

def main():
    regions,_,_=ev.data()
    skip={r[5] for g in ("train","cal") for r in regions[g][0]}
    _,test,extra,_=ev.panels()
    meta=file(net.META)
    ensure(digest(net.ART)==meta["sha"],"artifact")
    with np.load(net.ART,allow_pickle=False) as a:p=dict(a)
    original=ex.Unified()
    out={}
    for name in ("forms","yes",*ex.HOLD):
        rows=test[name]+extra.get(name,[])
        tokens=[ex.token(r.text) if r.text else "" for r in rows]
        ts=[r.text if t not in skip else "" for r,t in zip(rows,tokens)]
        ids=np.asarray([("controlled",r.source,r.group,"controlled",r.model,t if s else "")
                        for r,t,s in zip(rows,tokens,ts)])
        scores,aux,cos=net.predict(features(ts),p)
        scores["original"]=original.scores(ts)["mean"]
        r=out[name]=ev.summary(ids,scores,aux,cos,meta["cuts"]|{"original":0},True)
        r["overlap"]=sum(t in skip for t in tokens)
        print(name,r["known"],r["valid_known"],r["outside"],r["valid_outside"],r["overlap"],
              [(m,r[m]["correct"],r[m]["kept"],r[m]["hits"],r[m]["accepted_outside"]) for m in scores])
    if REPORT.exists():ensure(file(REPORT)==out,"replay")
    else:save(REPORT,out)

if __name__=="__main__":
    net.torch.set_num_threads(1)
    with threadpool_limits(1):work.guarded(main)
