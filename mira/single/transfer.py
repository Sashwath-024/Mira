"""Locked external checks and raw-text-only inference."""
import numpy as np
import torch
from threadpoolctl import threadpool_limits
from mira.pilot6 import bge
from .models import cnn_bank,outputs,clean
from .data import ROOT,BASE,file,save,direct,digest,ensure
from .evaluate import REPORT
from .external import VERSIONS


def load():
    r=file(REPORT)
    ensure(file(BASE/"network.json")==r["network"],"network")
    f=direct(ROOT/"runs"/r["run"]/"linear.npz")
    ensure(digest(f)==r["files"]["linear.npz"],"parameters")
    with np.load(f,allow_pickle=False) as a:
        return dict(a),cnn_bank(),r["cuts"]


def infer(bundle,texts):
    p,n,c=bundle
    x=np.array([clean(t) for t in texts])
    unique,inv=np.unique(x,return_inverse=True)
    v=bge.encode(unique.tolist())[inv]
    return outputs(p,n,x,v),c,x!=""


def assess(bundle,texts,family):
    scores,cuts,ok=infer(bundle,texts)
    result={}
    for name,p in scores.items():
        take=(p.max(1)>=cuts[name])&ok
        hit=(p.argmax(1)//2==family)&ok
        result[name]=dict(total=len(ok),accepted=int(take.sum()),family_correct=int(hit.sum()) if family.min()>=0 else None,
                          family_by_source=hit.reshape(-1,5).sum(0).tolist() if family.min()>=0 else None,
                          accepts_by_source=take.reshape(-1,5).sum(0).tolist() if family.min()>=0 else None)
    return result


def main():
    bundle=load()
    p=BASE/"external.json"
    ensure(digest(p)==file(ROOT/"reports/single-external-source.json")["sha256"],"external")
    a=file(p)
    ensure(a["versions"]==VERSIONS,"order")
    text=[t for row in a["answers"] for t in row[1:]]
    known=set(clean(v) for v in text)
    from .data import dataset,norm
    x,y,s,k,d=dataset()
    overlap=len(set(map(norm,known))&set(map(norm,x[s=="fit"])))
    report=dict(versions=VERSIONS,overlap_strings=overlap,unseen_versions=assess(bundle,text,np.tile([0,0,1,1,1],93)))
    for name in ("ground","psych"):
        src=ROOT/f"data/pilot11/{name}.json"
        ensure(digest(src)==file(ROOT/f"reports/pilot11-{name}-source.json")["sha256"],"previous")
        rows=file(src)["records"]
        ids=range(6,9) if name=="ground" else range(4,6)
        for i in ids:
            text=[t for m,h,j,t,stop in rows if m==i and stop in ("ok","stop")]
            report[f"{name}-{i}"]=assess(bundle,text,np.full(len(text),-1))
    save(ROOT/"reports/single-transfer.json",report)
    print({k:v["ensemble"] for k,v in report.items() if isinstance(v,dict)})


if __name__=="__main__":
    torch.set_num_threads(3)
    with threadpool_limits(limits=1,user_api="blas"):
        main()
