"""Post hoc stress replay. No tuning or threshold changes."""
import json,hashlib
import numpy as np
from threadpoolctl import threadpool_limits
from mira.pilot8.repeat import DEST,prompt
from mira.pilot8.audit import IDENTITY
from .evaluate import ROOT,REPORT,direct,digest,load,infer,stats,file,valid,key,CAP,PS,save,ensure


def main():
    r=file(REPORT)
    threshold=file(ROOT/"reports/pilot9.json")["budgets"]["8"]["verifier"]["cut"]
    folder=ROOT/"runs"/next(iter(r["runs"]))
    ensure(all(digest(folder/k)==h for k,h in r["files"].items()),"model")
    with np.load(folder/"model.npz",allow_pickle=False) as f:
        model=dict(f)
    with np.load(folder/"decisions.npz",allow_pickle=False) as f:
        original=(f["8-full"],f["8-count"])
    index=file(ROOT/"data/pilot8-repeat-index.json")
    ensure(hashlib.sha256(json.dumps(index,sort_keys=True).encode()).hexdigest()==file(ROOT/"reports/pilot8-repeat.json")["dataset"],"index")
    ps,refs,q=load("assess")
    for i,p in enumerate(PS):
        for m in range(15):
            path=direct(DEST/f"{m}-{p}.json")
            ensure(digest(path)==index[path.name],"repeat drift")
            for k,v in enumerate(file(path)["rows"]):
                q[i,m,k]=IDENTITY.sub("[redacted]",v["text"]) if valid(v,prompt(p,k),key(p,k,3),.9,CAP) else ""
    with threadpool_limits(limits=1):
        z,sim,count=infer(model,(ps,refs,q))[8]
    report={}
    for name,(scores,n) in {"original":original,"shifted":(z["full"],count)}.items():
        take=(scores.max(-1)/n.clip(min=1)>=threshold)&(n>0)
        a=stats(scores.argmax(-1),n,take)
        a["stress"]=take[:,10:].sum(0).tolist()
        report[name]=a
        print(name,a["selective"],a["stress"])
    save(ROOT/"reports/pilot9-retrospective.json",report)


if __name__=="__main__":
    main()
