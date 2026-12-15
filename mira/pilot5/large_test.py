"""Only a frozen eight-way detector may score the untouched ninth model."""
import argparse,re
import numpy as np
from threadpoolctl import threadpool_limits
from .collect import ROOT,direct,digest,file,ensure,save,HERE
from .evidence import Blocks,LARGE,LABELS,TEST,RECEIPT
from .models import Bank,training,scores
from .stats import BUDGETS,rejection
from .search import fingerprint,DEST


def assess(name):
    ensure(re.fullmatch(r"p5-[0-9]+",name),"run")
    folder=direct(ROOT/"runs"/name)
    report=file(folder/"results.json")
    search=file(DEST/"search.json")
    ensure(file(LARGE)["passed"] and file(RECEIPT)["passed"] and search["state"]=="complete","quality")
    ensure(report["dataset"]==search["dataset"]==file(RECEIPT)["sha256"] and
           search["selected"]==report["selected"] and search["reproduced"],"study mismatch")
    ensure(all(digest(HERE/n)==h for n,h in search["code"].items()),"changed code")
    ensure(report["hashes"]["decisions.npz"]==digest(folder/"decisions.npz"),"decisions")
    a,_,c=training()
    bank=Bank(a,c,full=True)
    ensure(fingerprint(bank)==search["baseline"],"bank")
    out=dict(held_model=LABELS[8],dataset=file(LARGE)["sha256"],conditions={})
    with np.load(folder/"decisions.npz",allow_pickle=False) as frozen:
        for e in ("base","new"):
            b=Blocks(TEST,[8],e)
            values=bank.predict(b)
            rows=out["conditions"][e]={}
            for n in BUDGETS:
                z=scores(values,n,report["selected"])
                rows[n]={}
                for method in ("raw","selected","joint","specialist","hierarchy"):
                    t=report["scenarios"][e][str(n)]["methods"][method]["temperature"]
                    unknown=z[method]/(t*max(1,n//8))
                    rows[n][method]=rejection(frozen[f"{e}-{n}-{method}"],unknown)
    save(folder/"unknown.json",out)
    print({e:v[8]["raw"] for e,v in out["conditions"].items()})


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("run")
    with threadpool_limits(1):
        assess(parser.parse_args().run)
