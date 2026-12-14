"""Post hoc reporting only. No refit, tuning, choice of threshold or new collection."""
import json
import numpy as np
from .collect import ROOT,atomic_text,digest
from .stats import compare
from .read import read,ensure
from .route import cube,sequence,BUDGETS
from .assets import LABELS


def run():
    r=json.loads((ROOT/"reports/pilot4.json").read_text())
    folder=ROOT/"runs"/next(iter(r["replication"]))
    ensure(digest(folder/"replay.npz")==r["replay_hash"],"replay mismatch")
    rows,audit,_=read()
    ensure(audit["sha256"]==r["meta"]["audit"]["sha256"],"data drift")
    keys=sorted(rows)
    idx=cube(keys,"native")
    attempts=np.array([rows[k]["attempts"] for k in keys])[idx]
    with np.load(folder/"logits.npz",allow_pickle=False) as archive:
        x=(archive["raw"]+archive["format"])/2
        held=x[np.arange(16)//4,idx.transpose(1,2,3,4,0)].transpose(4,0,1,2,3,5)
    policies=r["policies"]
    def diff(a,b):
        return compare(a["panels"],b["panels"])
    rand=policies["random"]["methods"]
    env=r["environments"]["shift"]["methods"]
    result=dict(ensemble_minus_fusion=diff(rand["ensemble"]["32"],rand["fusion"]["32"]),
                raw_minus_format=diff(rand["raw"]["32"],rand["format"]["32"]),
                shift={k:diff(v["matched_shifted"],v["matched_native"]) for k,v in env.items()},
                hard_attempts={},all_pairs={},comparisons={})
    with np.load(folder/"replay.npz",allow_pickle=False) as replay:
        for p in policies:
            order=replay[p]
            seq=sequence(held,order).reshape(16,8,-1,32,8)
            cost=sequence(attempts,order).reshape(16,8,-1,32).cumsum(3)
            # Reserve two attempts for each slot including its possible retry.
            result["hard_attempts"][p]={}
            for n in BUDGETS[1:]:
                allowed=(np.concatenate([cost[...,:1]*0,cost[...,:-1]],axis=3)+2<=n)
                scores=(seq*allowed[...,None]).sum(3)
                billed=np.where(allowed,cost,0).max(3)
                ensure(billed.max()<=n,"attempt cap")
                result["hard_attempts"][p][n]=dict(attempts=float(billed.mean()),slots=float(allowed.sum(3).mean()),
                    accuracy=float((scores.argmax(-1)==np.arange(8)[None,:,None]).mean()))
            pred=replay[p+"-32"].argmax(-1)
            ensure(np.array_equal(seq.sum(3).argmax(-1),pred),"scores")
        for i in range(8):
            for j in range(i+1,8):
                top=[int(np.argmax(np.array(u["values"])[:,i,j])) for u in r["utility"].values()]
                result["all_pairs"][LABELS[i]+"/"+LABELS[j]]=dict(
                    swaps=int((pred[:,i]==j).sum()+(pred[:,j]==i).sum()),development_top_index=top)
        for n in BUDGETS:
            a,b=(replay[f"{p}-{n}"].argmax(-1)[:,:,0]==np.arange(8) for p in ("targeted","fixed"))
            result["comparisons"][n]=dict(gains=int((a&~b).sum()),losses=int((b&~a).sum()),
                paired=compare(a.mean(1),b.mean(1)))
    atomic_text(ROOT/"reports/pilot4-followup.json",json.dumps(result,indent=2))


if __name__=="__main__":
    run()
