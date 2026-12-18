"""Evaluate one prespecified gallery experiment, twice, with no search."""
import time,platform,subprocess
from importlib.metadata import version
import numpy as np
from threadpoolctl import threadpool_limits
from mira.pilot7.stats import signflip
from mira.pilot6.stats import FAMILY,selective
from .model import fit,infer,load,Frozen,BUDGETS
from .tasks import SEED
from .collect import ROOT,HERE,LABELS,unknowns,ensure,save,file,digest,direct
from .audit import QUALITY

REPORT=ROOT/"reports/pilot8.json"


def cutoff(match,count):
    ensure(match.shape==(12,10),"calibration grid")
    usable=(count>0)&(match>=0)
    return float(np.sort(np.where(usable,match,-1.),axis=None)[11]) if usable.sum()>=109 else 0.


def stats(pred,count,take):
    target=np.arange(10)
    known=pred[:,:10]
    hit=(known==target)&(count[:,:10]>0)
    return dict(correct=int(hit.sum()),accuracy=float(hit.mean()),recall=hit.mean(0).tolist(),
        family=float(((FAMILY[known]==FAMILY)&(count[:,:10]>0)).mean()),
        confusion=np.eye(11,dtype=int)[np.where(count[:,:10]>0,known,10)].sum(0).tolist(),
        selective=selective(hit,take[:,:10]),
        correct_accept=float((hit&take[:,:10]).mean()),panels=hit.sum(1).tolist())


def primary(row,quality):
    a=row["methods"]["fusion"]
    b=row["methods"]["byte"]
    d=np.array(a["panels"])-np.array(b["panels"])
    rng=np.random.default_rng(SEED)
    interval=np.quantile(d[rng.integers(32,size=(10000,32))].mean(1)/10,[.025,.975])
    p=signflip(d)
    gates=dict(quality=quality,calibration=row["cal_possible"],gain=d.sum()>=32,positive=interval[0]>0,significant=p<.05,accuracy=a["correct"]>=224,
        protected=min(np.array(a["recall"])-b["recall"])>=-2/32,coverage=a["selective"]["accepted"]>=272,
        stress=bool(row["stress"]) and all(x<=3 for x in row["stress"]))
    return dict(delta=float(d.sum()/320),interval=interval.tolist(),p=p,panels=d.tolist(),
        gates={k:bool(v) for k,v in gates.items()},eligible_for_replication=all(gates.values()))


def compute(folder):
    q=file(QUALITY)
    model=fit(load("dev"))
    np.savez_compressed(folder/"model.npz",**model)
    old=Frozen()
    old.verify()
    cal=infer(model,load("cal"),old)
    cuts={n:cutoff(v,c) for n,(_,v,c) in cal.items()}
    data=load("assess")
    test=infer(model,data,old)
    result=dict(dataset=q["sha256"],bank=q["bank"],known=LABELS[:10],stress=[LABELS[i] for i in unknowns()],
                quality=q["passed"],budgets={})
    arrays={}
    for n in BUDGETS:
        z,match,count=test[n]
        take=(match>=cuts[n])&(count>0)
        prefix=str(n)+"-"
        row=dict(methods={},cut=cuts[n],cal_possible=bool((cal[n][1]>=0).sum()>=109),
                 cal_accepted=int(((cal[n][1]>=cuts[n])&(cal[n][2]>0)).sum()),
                 stress=take[:,10:].sum(0).tolist(),empty=int((count==0).sum()))
        for k,v in z.items():
            pred=v.argmax(-1)
            row["methods"][k]=stats(pred,count,take)
            arrays[prefix+k]=v
        for k,v in dict(count=count,match=match,take=take,cal=cal[n][1],cal_count=cal[n][2]).items():
            arrays[prefix+k]=v
        result["budgets"][str(n)]=row
    result["primary"]=primary(result["budgets"]["8"],q["passed"])
    np.savez_compressed(folder/"decisions.npz",**arrays)
    result["files"]={n:digest(folder/n) for n in ("model.npz","decisions.npz")}
    save(folder/"results.json",result)
    return result


def main():
    runs={}
    last=None
    for _ in range(2):
        folder=direct(ROOT/"runs"/f"p8-{time.time_ns()}")
        folder.mkdir()
        meta=dict(start=time.time(),cost=0,seed=SEED,python=platform.python_version(),
            versions={k:version(k) for k in ("numpy","scikit-learn","scipy")},
            git=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
            code={p.name:digest(p) for p in HERE.glob("*.py")})
        print(folder.name,flush=True)
        with threadpool_limits(limits=1):
            result=compute(folder)
        meta.update(end=time.time())
        save(folder/"metadata.json",meta)
        runs[folder.name]=meta
        ensure(last is None or last==result,"replay mismatch")
        last=result
    if REPORT.exists():
        ensure(last=={k:v for k,v in file(REPORT).items() if k!="runs"},"drift")
    else:
        save(REPORT,dict(last,runs=runs))
    print(last["primary"])


if __name__=="__main__":
    main()
