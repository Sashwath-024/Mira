"""Locked conservative display with a matched prior control."""
from .family import partitions,restore_current,restore,infer,np,threadpool_limits,ROOT,save,file,digest,RESULT,ensure
REPORT=ROOT/"reports/current-consensus.json"

def decision(pred):
    old,s=pred["prior"]
    p,_=pred["target"]
    agree=old.argmax(1)==p.argmax(1)
    return p.argmax(1),np.where(agree,np.minimum(old.max(1),p.max(1)),-1.)

def threshold(pred,cal):
    _,s=decision(pred)
    known=np.array([r.y<3 for r in cal])
    levels=[.7,float(np.quantile(s[known],.7))]
    for name in sorted({r.model for r in cal if r.y==3}):
        v=s[[r.model==name for r in cal]]
        levels.append(float(np.nextafter(np.quantile(v,.9),np.inf)))
    return max(levels)

def score(pred,cut,a):
    winner,v=decision(pred)
    p,s=pred["prior"]
    y=np.array([r.y for r in a])
    ok=np.array([bool(r.text) for r in a])
    known=y<3
    keep=(v>=cut)&ok
    n=int((keep&known).sum())
    prior=(s>=np.sort(s[known&ok])[-n])&ok if n else np.zeros(len(y),bool)
    def measure(idx):
        return dict(n=int(idx.sum()),accepted=int(keep[idx].sum()),correct=int((keep[idx]&(winner[idx]==y[idx])).sum()),
           reference=int(prior[idx].sum()),reference_correct=int((prior[idx]&(p[idx].argmax(1)==y[idx])).sum()))
    return dict(known=measure(known),outside=measure(~known),
           per={m:measure(np.array([r.model==m for r in a])) for m in sorted(set(r.model for r in a))})

def main():
    _,_,cal,test=partitions()
    models,_=restore()
    pars,_=restore_current()
    def apply(a):
        return infer(models,pars,[r.text for r in a])
    pred=apply(cal)
    cut=threshold(pred,cal)
    out=dict(sha=digest(RESULT),threshold=cut,cal=score(pred,cut,cal),tests={})
    print(cut,out["cal"]["known"],flush=True)
    for name in sorted(set(r.source for r in test)):
        a=[r for r in test if r.source==name]
        if name in ("phi-2","chatglm2-6b","write"):
            source="dec" if name=="write" else "alpaca"
            a.extend(r for r in test if r.source==source and r.y<3)
        pred=apply(a)
        result=out["tests"][name]=score(pred,cut,a)
        for key,(p,s) in pred.items():
            old=file(RESULT)
            known=np.array([r.y<3 for r in a])
            valid=np.array([bool(r.text) for r in a])
            ensure(int(((s>=old["cuts"][key]["strict"])&known&valid).sum())==
                   old["tests"][name][key]["known"]["filters"]["strict"][0],"replay")
        print(name,result["known"]["accepted"],result["outside"]["accepted"],flush=True)
    if REPORT.exists():
        ensure(file(REPORT)==out,"repeat")
    else:
        save(REPORT,out)
if __name__=="__main__":
    with threadpool_limits(limits=1):
        main()
