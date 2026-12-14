"""Assess held-out evidence. All files are local. Does not access historical evaluation panels."""
import argparse
import json
import re
from collections import Counter
from hashlib import sha256
import numpy as np
from mira.storage import atomic_text,direct
from .collect import LABELS,digest,ROOT,KINDS
from .evidence import read,require
from .fit import features
from .sequence import schedule,replay,spend,BUDGETS,POLICIES
from .stats import score,uncertainty,compare,holm_two


def evaluate(folder):
    folder=direct(folder)
    meta=json.loads(direct(folder/"training.json").read_text())
    require(meta["status"]=="complete","incomplete fit")
    for name,h in meta["hashes"].items():
        require(re.fullmatch("[A-Za-z0-9.-]+",name) and digest(folder/name)==h,"fit drift")
    rows,audit,_=read()
    require(meta["audit"]==audit,"different input data")
    f=features(rows)
    plans=schedule(f)
    report={"training":meta,"labels":LABELS,"interventions":KINDS,"policies":{},"diagnostics":{}}
    for policy in POLICIES:
        seqs=[order for p in range(10) for m in range(5) for order in plans[p,p,m][policy]]
        report["policies"][policy]=dict(budgets={n:spend(plans,rows,policy,n) for n in BUDGETS},
                first=Counter(KINDS[o[0]] for o in seqs),methods={})
    recorded={}
    with np.load(folder/"logits.npz",allow_pickle=False) as data:
        for name in data.files:
            logits=data[name]
            # Direct held-out scores per category, no assistance from the other categories.
            held=np.stack([logits[p,:,p] for p in range(10)])
            report["diagnostics"][name]={kind:dict(single=score(held[:,:,k:k+1,0]),
                                                       pair=score(held[:,:,k:k+1,1]))
                                            for k,kind in enumerate(KINDS)}
            for policy in POLICIES:
                methods=report["policies"][policy]["methods"]
                curve=methods[name]={}
                for n in BUDGETS:
                    x,y,temps=replay(logits,plans,policy,n)
                    if n==16:
                        require(np.allclose(x,held[:,:,:,1].sum(2)[:,:,None,:]),"order dependence")
                    curve[n]=dict(score(x),raw=uncertainty(x),calibrated=uncertainty(y),temperatures=temps)
                    recorded[f"{name}_{policy}_{n}"]=y
    methods=report["policies"]["random"]["methods"]
    a=compare(methods["objective"][16],methods["ordered"][16])
    b=compare(report["policies"]["adaptive"]["methods"]["combined"][8],
              report["policies"]["fixed"]["methods"]["combined"][8])
    holm_two(a,b)
    report["tests"]={"transition_minus_ordered_16":a,"adaptive_minus_fixed_8":b}
    report["sensitivity"]={name:compare(methods[name][16],methods["length"][16])
                           for name in ("char","behaviour","encoder","combined","fusion")}
    report["effective_orders"]={pol:len(plans[0,0,0][pol]) for pol in POLICIES}
    predfile=folder/"policy-scores.npz"
    if predfile.exists():
        with np.load(direct(predfile),allow_pickle=False) as data:
            require(set(data.files)==set(recorded) and all(np.array_equal(data[k],v) for k,v in recorded.items()),
                    "changed predictions")
    else:
        with direct(predfile).open("xb") as stream:
            np.savez_compressed(stream,**recorded)
    report["prediction_sha256"]=digest(predfile)
    encoded=json.dumps(report,indent=2)
    path=folder/"results.json"
    if path.exists():
        require(direct(path).read_text()==encoded,"report drift")
    else:
        atomic_text(path,encoded)
    print(report["tests"])
    print("Report",path)


if __name__=="__main__":
    args=argparse.ArgumentParser()
    args.add_argument("run")
    name=args.parse_args().run
    if not re.fullmatch("pilot3-[0-9]+",name):
        raise ValueError("invalid run")
    evaluate(ROOT/"runs"/name)
