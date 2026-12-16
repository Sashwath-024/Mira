"""Post hoc audit of complete panels and high-confidence unknowns. Never changes a decision."""
from .data import ROOT,REPORT,file,save,digest,ensure,LABELS
from .tasks import task,TEST
from .stats import interval
from scipy.special import softmax
from collections import Counter
import numpy as np


def main():
    report=file(ROOT/"reports/pilot6.json")
    folder=ROOT/"runs"/next(iter(report["runs"]))
    quality=file(REPORT)
    ensure(digest(folder/"decisions.npz")==report["hashes"]["decisions.npz"] and
           report["dataset"]==quality["sha256"],"artifact")
    missing=np.zeros((40,12),bool)
    losses=[Counter() for _ in range(12)]
    for m,p,e,k,_ in quality["issues"]:
        losses[m][task(p,k,e)["kind"]]+=1
        if e=="blind":
            missing[p-32,m]=True
    complete=~missing[:,:10].any(1)
    out=dict(known_complete_panels=int(complete.sum()),losses=dict(zip(LABELS,losses)),methods={})
    with np.load(folder/"decisions.npz",allow_pickle=False) as z:
        fixed=z["blind-8-fixed"].argmax(2)==np.arange(10)
        for method in ("fixed","challenge","weighted","selected_raw","adaptive","global","attention","hybrid","challenge_hybrid"):
            x=z["blind-8-"+method]
            pred=x.argmax(2)
            hit=pred==np.arange(10)
            delta=hit.mean(1)-fixed.mean(1)
            row=out["methods"][method]=dict(correct=int(hit.sum()),delta=float(delta.mean()),interval=interval(delta),
                  full_support_accuracy=float(hit[complete].mean()),qwen_hits_complete=int(hit[complete,1].sum()),
                  qwen_all_valid=int(hit[~missing[:,1],1].sum()),qwen_valid=int((~missing[:,1]).sum()))
            name="unknown-8-"+method
            if name in z:
                t=report["temperatures"]["8"][method]
                prob=softmax(z[name]/t,axis=-1)
                row["unknown"]={}
                for i,m in enumerate((10,11)):
                    p=prob[:,i]
                    ok=~missing[:,m]
                    high=p.max(1)>=.90
                    row["unknown"][LABELS[m]]=dict(full_ten=int(ok.sum()),false_accept_full=int((high&ok).sum()),
                        false_accept_incomplete=int((high&~ok).sum()),forced=np.bincount(p.argmax(1),minlength=10).tolist(),
                        mean_confidence=float(p.max(1).mean()))
            if method in ("fixed","challenge"):
                print(method,row)
    save(ROOT/"reports/pilot6-sensitivity.json",out)
    print("complete",out["known_complete_panels"])


if __name__=="__main__":
    main()
