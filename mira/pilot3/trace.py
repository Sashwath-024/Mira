"""Archive the complete task order for each held episode and check archived predictions."""
import argparse
import json
import re
import numpy as np
from .collect import ROOT,direct,atomic_text,digest
from .evidence import read,require
from .fit import features
from .sequence import schedule,accumulate,POLICIES,BUDGETS
from .stats import score


def verify(folder):
    results=json.loads(direct(folder/"results.json").read_text())
    rows,audit,_=read()
    require(audit==results["training"]["audit"],"audit mismatch")
    require(digest(folder/"policy-scores.npz")==results["prediction_sha256"],"scores changed")
    require(digest(folder/"logits.npz")==results["training"]["hashes"]["logits.npz"],"training changed")
    f=features(rows)
    plans=schedule(f)
    trace={}
    for p in range(10):
        for m in range(5):
            trace[f"{p}-{m}"]={policy:ranks.tolist() for policy,ranks in plans[p,p,m].items()}
    filename=folder/"held-orders.json"
    atomic_text(filename,json.dumps(trace,sort_keys=True))
    checked=0
    with np.load(folder/"policy-scores.npz",allow_pickle=False) as z, np.load(folder/"logits.npz",allow_pickle=False) as logits:
        for name in logits.files:
            base=logits[name]
            for n in BUDGETS:
                for policy in POLICIES:
                    saved=z[f"{name}_{policy}_{n}"]
                    entry=results["policies"][policy]["methods"][name][str(n)]
                    for p in range(10):
                        for m in range(5):
                            route=np.array(trace[f"{p}-{m}"][policy])
                            reconstructed=accumulate(base[p,m,p],route,n)/entry["temperatures"][p]
                            require(np.array_equal(saved[p,m],reconstructed),"route mismatch")
                    require(score(saved)["confusion"]==entry["confusion"],"confusion mismatch")
                    checked+=1
        require(checked==len(z.files),"unmatched predictions")
    print("Verified",checked,"policy score arrays. Held orders SHA256",digest(filename))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("run")
    name=p.parse_args().run
    if not re.fullmatch("pilot3-[0-9]+",name):
        raise ValueError("invalid run name")
    verify(direct(ROOT/"runs"/name))
