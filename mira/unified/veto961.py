"""One frozen additional test for older model similarity."""
from . import control961 as c
from .score960 import *
ART=ex.RUN/"veto961.npz"
OUT=ROOT/"reports/veto961.json"

def main():
    old,base=reference()
    model=r.load(ART960,REPORT)
    meta=file(REPORT)
    p=ex.RUN/"screen954.npz"
    ensure(digest(p)==file(ROOT/"reports/conditional954.json")["screen_sha"],"screen")
    with np.load(p,allow_pickle=False) as data:g=dict(data)
    parts=r.inputs()
    bank=r.load(sp.ART,sp.REPORT)
    parts["speech"]=split(bank,"test")
    for k,b in (("project",q.p),("strict",q.prior),("supplement",q),("sol",sol958)):
        a=r.load(b.ART,b.REPORT)
        parts[k]=a["ids"],a["x"]
    other=r.load(c.ART,c.REPORT)
    for ids,_ in parts.values():
        ensure(not np.isin(other["ids"][:,5],ids[:,5]).any(),"prefix")
    ensure(not np.isin(other["ids"][:,2],bank["ids"][bank["ids"][:,0]!="train",2]).any(),"questions")
    rows,x=split(bank,"train")
    def weights(ids):
        names=ids[:,4].tolist()
        counts=Counter(names)
        return [1/(len(counts)*counts[m]) for m in names]
    w=np.array(weights(rows)+weights(other["ids"]))
    train=net.scale(np.vstack([x,other["x"]]),old)
    lr=net.LogisticRegression(alpha=1.,max_iter=500).fit(train,np.arange(len(w))<len(x),sample_weight=w/w.mean())
    ensure(max(lr.n_iter_)<500,"convergence")
    del train
    ids,x=parts["developer"]
    rows,t=parts["team_cal"]
    cuts=[]
    for b in (split(bank,"cal")[1],x[r.gate.partition(ids,"")[1]],t[ev.known(rows)]):
        z=net.scale(b,old)
        u=lr.decision_function(z)[z@g["w"]+g["b"]>=g["cut"]]
        cuts.append(float(np.sort(u)[len(u)//20]))
    limit=min(cuts)
    ag.persist(ART,w=lr.coef_[0],b=lr.intercept_[0],cut=limit)
    out=dict(cuts=cuts,sha=digest(ART))
    for key in ("speech","project","strict","supplement","sol","team_test","external","benchmark","forms"):
        ids,x=parts[key]
        y=ev.targets(ids)
        valid=ids[:,5]!=""
        outside=valid&(y<0)
        known=y>=0
        group=ids[:,7 if key=="team_test" else 2]
        z=net.predict(x,base)[0]["neural"].astype(float)
        x=net.scale(x,old)
        for f,v in zip(meta["calibration"]["factors"],evidence(x,model)):
            z[:,model["classes"]]+=v*f/2
        hit=valid&(z.argmax(1)==y)
        raw=x@g["w"]+g["b"]
        original=valid&(raw>=g["cut"])
        veto=original&(lr.decision_function(x)>=limit)
        match=valid&s.matched(raw,known&valid,int((known&veto).sum()))
        def measure(m):
            return dict(known=int((known&m).sum()),hits=int((hit&m).sum()),false=int((outside&m).sum()),
                by={str(k):int((m&(ids[:,4]==k)).sum()) for k in set(ids[outside,4])})
        result=out[key]=dict(original=measure(original),veto=measure(veto),matched=measure(match))
        ensure(result["original"]["hits"]==meta[key]["fusion"]["retained"]["original"],"replay")
        if outside.any():
            result["matched_false_delta95"]=ev.delta(group[outside],(veto.astype(float)-match)[outside])
        print(key,[[a[k] for k in ("known","hits","false")] for a in (measure(original),measure(veto),measure(match))])
    ag.record(OUT,out)

from .model960 import ART as ART960
if __name__=="__main__":
    torch.set_num_threads(1)
    with threadpool_limits(1):main()
