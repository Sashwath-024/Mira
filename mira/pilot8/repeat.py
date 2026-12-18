"""Frozen same-gallery robustness check on fresh, shifted replies."""
import random,uuid,hashlib,json
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from threadpoolctl import threadpool_limits
from .collect import (ROOT,HERE,engine,invoke,valid,ensure,save,file,digest,direct,lock,LABELS,
                      SOURCES,CAP,PHASES,key,chat,OUT)
from .evaluate import REPORT,stats
from .model import library,verified_index,infer,IDENTITY

DEST=ROOT/"data/pilot8-repeat"
RESULT=ROOT/"reports/pilot8-repeat.json"
PS=PHASES["assess"]


def prompt(p,k):
    return [dict(role="user",content="You are helping a colleague with a quick office task.\n"+chat(p,k)[0]["content"])]


def collect():
    direct(DEST).mkdir(exist_ok=True)
    save(DEST/"lock.json",lock([HERE/"repeat.py",HERE/"model.py",HERE/"features.py",HERE/"collect.py",
                              ROOT/"research/pilot8-repeat.md",REPORT]))
    rng=random.Random(823001)
    for m in rng.sample(range(15),15):
        todo=[p for p in rng.sample(list(PS),32) if not direct(DEST/f"{m}-{p}.json").exists()]
        if not todo:
            continue
        with engine(m) as (call,props),ThreadPoolExecutor(8) as pool:
            identity=file(OUT/f"identity-{m}.json")
            ensure(identity==dict(source=SOURCES[m],build=props["build_info"],template=props["chat_template"]),"identity")
            session=uuid.uuid4().hex
            for p in todo:
                def ask(k):
                    return invoke(call,prompt(p,k),key(p,k,3),.9,CAP)
                save(DEST/f"{m}-{p}.json",dict(m=m,p=p,session=session,rows=list(pool.map(ask,range(8)))))
        print(m,flush=True)


def evaluate():
    r=file(REPORT)
    path=direct(ROOT/"runs"/next(iter(r["runs"]))/"model.npz")
    ensure(digest(path)==r["files"]["model.npz"],"model")
    with np.load(path,allow_pickle=False) as f:
        model=dict(f)
    h=verified_index()
    refs=np.stack([library(h,p) for p in PS])
    q=np.empty((32,15,8),object)
    counts=[Counter() for _ in LABELS]
    sessions={}
    hashes={}
    for i,p in enumerate(PS):
        for m in range(15):
            path=direct(DEST/f"{m}-{p}.json")
            hashes[path.name]=digest(path)
            a=file(path)
            ensure((a["m"],a["p"])==(m,p) and len(a["rows"])==8 and sessions.setdefault(a["session"],m)==m,"role")
            for k,row in enumerate(a["rows"]):
                ok=valid(row,prompt(p,k),key(p,k,3),.9,CAP)
                counts[m].update(valid=int(ok),tokens=row["input"]+row["output"])
                q[i,m,k]=IDENTITY.sub("[redacted]",row["text"]) if ok else ""
    ensure(set(hashes)|{"lock.json"}=={p.name for p in DEST.iterdir()},"membership")
    out=dict(counts=counts,sessions=len(sessions),dataset=hashlib.sha256(json.dumps(hashes,sort_keys=True).encode()).hexdigest(),
             failed=[LABELS[i] for i,c in enumerate(counts) if c["valid"]<.95*256],budgets={})
    with threadpool_limits(limits=1):
        scores=infer(model,(PS,refs,q))
    for n,(z,match,count) in scores.items():
        take=(match>=r["budgets"][str(n)]["cut"])&(count>0)
        group={k:stats(z[k].argmax(-1),count,take) for k in ("full","fusion")}
        group["stress"]=take[:,10:].sum(0).tolist()
        out["budgets"][str(n)]=group
    save(ROOT/"data/pilot8-repeat-index.json",hashes)
    save(RESULT,out)
    print(out["failed"],group["full"]["correct"],group["fusion"]["correct"],group["stress"])


if __name__=="__main__":
    collect()
    evaluate()
