"""Finite development-only comparison. No assessment or calibration answers are read."""
import json,time,platform,subprocess
import numpy as np
from threadpoolctl import threadpool_limits
from .collect import ROOT,direct,file,save,digest,ensure,HERE,hashlib
from .evidence import Blocks,DEV,RECEIPT
from .models import Bank,training
from .stats import summary

SEEDS=(17,43,91,137,211)
WEIGHTS=(0.,.25,.50,.75,1.)
DEST=ROOT/"runs/pilot5-search"


def accepts(base,trial):
    return bool(np.mean([m["accuracy"] for m in trial])>np.mean([m["accuracy"] for m in base])+1e-10 and
        all(b["accuracy"]<=t["accuracy"] and t["coverage"]>=b["coverage"] for b,t in zip(base,trial,strict=True)) and
        np.mean([t["macro_f1"]-b["macro_f1"] for b,t in zip(base,trial)])>=-.01 and
        np.mean([t["ece"]-b["ece"] for b,t in zip(base,trial)])<=.02)


def evidence(x):
    return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()


def fingerprint(model):
    obj=hashlib.sha256()
    obj.update(json.dumps({k:int(v) for k,v in model.vec.vocabulary_.items()},sort_keys=True).encode())
    for t in (model.vec.idf_,model.raw.coef_,model.raw.intercept_,model.joint.coef_,model.joint.intercept_):
        obj.update(t.tobytes())
    return obj.hexdigest()


def run():
    status=file(RECEIPT)
    direct(DEST).mkdir(exist_ok=True)
    out=DEST/"search.json"
    log=direct(DEST/"ledger.jsonl")
    ensure(not out.exists() and not log.exists(),"search already recorded")
    start=time.monotonic()
    cpu=time.process_time()
    report=dict(dataset=status["sha256"],git=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(),
                python=platform.python_version(),budget_cpu_s=7200,device="CPU",cost=0,selected=0.,
                code={name:digest(HERE/name) for name in ("models.py","search.py","stats.py","evidence.py")},
                hypothesis="More verifier weight may transfer better but can amplify parsing errors.",
                records=[],state="disabled")
    def elapsed():
        return dict(seconds=time.monotonic()-start,cpu=time.process_time()-cpu)
    def record(value):
        report["records"].append(value)
        with log.open("a",encoding="utf8") as f:
            f.write(json.dumps(value)+"\n")
    try:
        if not status["passed"]:
            report["reason"]="completion"
            return
        a,_,b=training()
        dev=[Blocks(DEV,range(8),mode) for mode in ("base","tight")]
        def predict(ids):
            model=Bank(a,b,ids)
            values=[model.predict(q) for q in dev]
            scores=np.stack([np.concatenate([v[k].sum(2) for v in values]) for k in ("raw","joint")])
            return scores,fingerprint(model)
        x,h=predict(None)
        y,j=predict(None)
        ensure(np.array_equal(x,y) and h==j,"baseline mismatch")
        report.update(baseline=h,dev_hash=evidence(x),reproduced=True)
        report["state"]="started"
        rows={w:[] for w in WEIGHTS}
        for seed in SEEDS:
            ensure(elapsed()["cpu"]<7150,"CPU budget")
            idx=np.random.default_rng(seed).integers(16,size=16)
            times=elapsed()
            scores,ck=predict(idx)
            for w in WEIGHTS:
                z=(1-w)*scores[0]+w*scores[1]
                met=summary(z,False)
                rows[w].append(met)
                record(dict(seed=seed,weight=w,train_panels=idx.tolist(),checkpoint=ck,logits=evidence(z),
                            metrics=met,start=times,end=elapsed()))
                ensure(elapsed()["cpu"]<=7200,"CPU budget")
        means={w:dict(accuracy=float(np.mean([s["accuracy"] for s in rows[w]])),
                      eligible=accepts(rows[0.],rows[w])) for w in WEIGHTS}
        report.update(state="complete",candidates=means,
                      selected=max([w for w in WEIGHTS if w==0. or means[w]["eligible"]],key=lambda w:means[w]["accuracy"]))
    except Exception as exc:
        report.update(state="failed",error=type(exc).__name__)
        record(dict(failure=type(exc).__name__,end=elapsed()))
        raise
    finally:
        report.update(elapsed())
        save(out,report)
        save(ROOT/"reports/pilot5-search.json",report)
        print(report["state"],report["selected"],elapsed())


if __name__=="__main__":
    with threadpool_limits(1):
        run()
