"""Replay a single precommitted analysis. No search or threshold overrides."""
import time,platform,subprocess
from importlib.metadata import version
import numpy as np
from threadpoolctl import threadpool_limits
from .collect import ROOT,direct,digest,ensure,save,file,LABELS,HERE
from .data import Rows,QUALITY
from .tasks import DEV,CAL,TEST,KINDS
from .frozen import Frozen
from .policy import POLICIES,learn,sequence,mask
from .novelty import train,scores,summarize,cutoff
from .stats import recognition,rejection,compare,versus

BUDGETS=(4,6,8,10,1450,1800)
REPORT=ROOT/"reports/pilot7.json"


def compute(folder):
    q=file(QUALITY)
    ensure(q["max_input"]<=256,"token reservation")
    f=Frozen()
    f.verify()
    ref=f.reference()
    dev,cal=[f.encode(Rows(p)) for p in (DEV,CAL)]
    tab=learn(dev["z"][:,:10],dev["kind"][:,:10])
    result=dict(dataset=q["sha256"],quality=q["passed"],known=LABELS[:10],unknown=LABELS[12:],
        global_utility=dict(zip(KINDS,tab[0].mean(1).tolist())),scenarios={})
    arrays=dict(utility=tab[0],stable=tab[1],weights=tab[2],reference=ref)
    frozen={}
    for policy in POLICIES:
        od,oc=[sequence(b,policy,tab) for b in (dev,cal)]
        for n in BUDGETS:
            a,c=[summarize(b,mask(b["cost"],order,n),ref) for b,order in ((dev,od),(cal,oc))]
            models=train(a)
            cs=scores(c,models)
            cuts={name:cutoff(v,c["count"]) for name,v in cs.items()}
            # If rank 108 falls among empty episodes, keep every usable episode.
            for name in cuts:
                if not np.isfinite(cuts[name]):
                    cuts[name]=float(np.finfo(float).max)
            frozen[policy,n]=models,cuts
            prefix=f"{policy}-{n}-"
            arrays[prefix+"cal-count"]=c["count"]
            for name,v in cs.items():
                arrays[prefix+"cal-"+name]=v
            for name,model in models.items():
                arrays[prefix+"fit-"+name]=np.r_[model[0].mean_,model[0].scale_,model[-1].coef_[0],model[-1].intercept_]
    test=f.encode(Rows(TEST))
    for policy in POLICIES:
        order=sequence(test,policy,tab)
        arrays[policy+"-order"]=order
        for n in BUDGETS:
            prefix=f"{policy}-{n}-"
            selected=mask(test["cost"],order,n)
            b=summarize(test,selected,ref)
            models,cuts=frozen[policy,n]
            values=scores(b,models)
            row=recognition(b)
            row["selection"]=np.eye(10)[test["kind"][:,:10]][selected[:,:10]].sum(0).astype(int).tolist()
            if n>10:
                ensure(b["tokens"].max()<=n,"cap")
            row["rules"]={}
            for k,v in b.items():
                if k!="x":
                    arrays[prefix+k]=v
            for name,s in values.items():
                metrics,take=rejection(b,s,cuts[name])
                usable=arrays[prefix+"cal-count"]>0
                metrics["calibration_coverage"]=float(((arrays[prefix+"cal-"+name]<=cuts[name])&usable).mean())
                metrics["calibration_possible"]=bool(usable.sum()>=108)
                row["rules"][name]=metrics
                arrays[prefix+"score-"+name]=s
                arrays[prefix+"accept-"+name]=take
            result["scenarios"].setdefault(str(n),{})[policy]=row
    for n,group in result["scenarios"].items():
        for policy,row in group.items():
            pred=arrays[f"{policy}-{n}-pred"]
            row["vs"]={other:versus(pred,arrays[f"{other}-{n}-pred"]) for other in ("fixed","global","adaptive")}
            if n=="10":
                for key in ("pred","tokens","accept-pooled","score-pooled"):
                    np.testing.assert_array_equal(arrays[policy+"-10-"+key],arrays["fixed-10-"+key])
    six=result["scenarios"]["6"]
    rules=six["fixed"]["rules"]
    result["primary"]=compare(arrays["fixed-6-accept-confidence"],arrays["fixed-6-accept-pooled"],
                                rules["confidence"],rules["pooled"],q["passed"] and rules["pooled"]["calibration_possible"])
    for name in ("weak","portfolio"):
        a=six[name]
        tests=dict(quality=q["passed"])
        for other in ("global","adaptive"):
            b=six[other]
            x,y=[r["rules"]["pooled"] for r in (a,b)]
            tests[other+"_gain"]=a["vs"][other]["delta"]>=.03
            tests[other+"_recall"]=a["vs"][other]["worst_change"]>=-.05
            tests[other+"_tokens"]=a["tokens"]<=1.05*b["tokens"]
            tests[other+"_coverage"]=abs(x["false_reject"]-y["false_reject"])<=.05+1e-12
            tests[other+"_fa"]=x["fa"]<=y["fa"]+.05+1e-12
            tests[other+"_calibration"]=x["calibration_possible"] and y["calibration_possible"]
        a["gates"]=tests
    np.savez_compressed(folder/"decisions.npz",**arrays)
    result["sha256"]=digest(folder/"decisions.npz")
    save(folder/"results.json",result)
    return result


def main():
    runs={}
    previous=None
    for _ in range(2):
        folder=direct(ROOT/"runs"/f"p7-{time.time_ns()}")
        folder.mkdir()
        start=time.time()
        meta=dict(git=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
                  code={p.name:digest(p) for p in HERE.glob("*.py")},start=start,cost=0,
                  python=platform.python_version(),versions={k:version(k) for k in ("numpy","scikit-learn","scipy")})
        with threadpool_limits(limits=1):
            result=compute(folder)
        meta.update(end=time.time())
        runs[folder.name]=meta
        save(folder/"metadata.json",meta)
        print(folder.name,result["sha256"],flush=True)
        ensure(previous is None or result==previous,"replay mismatch")
        previous=result
    if REPORT.exists():
        ensure(result=={k:v for k,v in file(REPORT).items() if k!="runs"},"published result changed")
    else:
        save(REPORT,dict(result,runs=runs))
    print(result["primary"])


if __name__=="__main__":
    main()
