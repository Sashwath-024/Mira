"""Validate by split before extracting observations. No execution of candidate programs."""
import re
import json
from collections import defaultdict,Counter
import numpy as np
from .collect import (file,ROOT,digest,DATA,ensure,valid,hashlib,REPAIR,SOURCES,save,location,TARGET)
from .study import OUT,schedule,batch_path,manifest,repaired
from .tasks import GRID,spec,key,TEST,FIT,DEV,CAL,AUX
from mira.pilot4.read import IDENTITY as PRIOR,forms
IDENTITY=re.compile(PRIOR.pattern+r"|\b7b\b|\bqwen(?:2[.]5)?(?:-coder)?-?(?:0[.]5|1[.]5|7)b\b",re.I)
from mira.pilot3.verify import structure
from mira.pilot2.assets import check

RECEIPT=ROOT/"reports/pilot5-quality.json"
LARGE=ROOT/"reports/pilot5-unknown-quality.json"
LABELS=[m["label"] for m in SOURCES]


def audit(large=False):
    repaired()
    ensure(file(OUT/"lock.json")==manifest(),"frozen study changed")
    sessions={}
    hashes={}
    seeds={}
    templates={}
    frames=defaultdict(set)
    repeats=defaultdict(set)
    total=defaultdict(Counter)
    durations=[]
    issues=[]
    seen=set()
    for p,panel in enumerate(GRID):
        for k,q in enumerate(panel):
            norm=" ".join(q["prompt"].casefold().split())
            ensure(norm not in seen,"duplicate prompt")
            seen.add(norm)
    for m,group,jobs in schedule(large):
        if m not in templates:
            check(TARGET if large else location(m),SOURCES[m]["sha256"])
            if not large:
                templates[m]=hashlib.sha256(file(DATA/f"source-{m}.json")["template"].encode()).hexdigest()
        for p,e in jobs:
            path=batch_path(m,p,e)
            a=file(path)
            ensure((a["m"],a["p"],a["e"])==(m,p,e) and len(a["answers"])==8,"batch id")
            ensure(templates.setdefault(m,a["template"])==a["template"],"wrong chat template")
            ensure(sessions.setdefault(a["session"],(m,group))==(m,group),"session overlap")
            hashes[path.name]=digest(path)
            name="/".join([LABELS[m],"assessment" if p>=24 else "development",e])
            s=total[name]
            for k,r in enumerate(a["answers"]):
                chat,temp=spec(p,k,e)
                seed=key(m,p,k,e)
                cell=(m,p,k,e=="repeat" or (e=="tight" and p<16))
                ensure(seeds.setdefault(seed,cell)==cell,"unexpected seed collision")
                ok=valid(r,chat,seed,temp,512)
                s["slots"]+=1
                s["valid"]+=int(ok)
                s["input"]+=r["input"]
                s["output"]+=r["output"]
                s["latency_ms"]+=r["ms"]
                s[r["stop"]]+=1
                s["redacted"]+=int(bool(IDENTITY.search(r["text"])))
                if not ok:
                    issues.append((m,p,k,e,r["stop"]))
                elif r["text"]:
                    repeats[" ".join(r["text"].lower().split())].add(p)
                frames[p,e,k].add(r["rendered"])
                durations.append(r["utc"])
    disk={f.name for f in OUT.glob("*.json") if f.name!="lock.json" and f.name.startswith("8-")==large}
    ensure(set(hashes)==disk and sum(t["slots"] for t in total.values())==(384 if large else 9472),"grid mismatch")
    summary=dict(sha256=hashlib.sha256(json.dumps(hashes,sort_keys=True).encode()).hexdigest(),
                 counts=total,sessions=len(sessions),distinct_seeds=len(seeds),templates=templates,
                 first=min(durations),last=max(durations),issues=issues,frames=Counter(map(len,frames.values())),
                 duplicate_strings=sum(len(v)>1 for v in repeats.values()),passed=all(t["valid"]>=.95*t["slots"] for t in total.values()))
    save(OUT.parent/("pilot5-large-index.json" if large else "pilot5-index.json"),hashes)
    save(LARGE if large else RECEIPT,summary)
    print(summary["sha256"],summary["passed"],len(issues),summary["sessions"])
    return summary


def one_key(items):
    if len(items)!=1:
        raise ValueError("one key only")
    return dict(items)


def features(t,q):
    kind=q["kind"]
    target=q["key"]
    t=t.strip()
    shape=(0,)*17
    parsed=correct=compliant=off=wrong_sign=0
    if kind=="code":
        shape=structure(t)
        parsed=shape[0]
        compliant=shape[1] and not shape[15] and len(t.splitlines())<=4
    elif kind=="constraint":
        compliant=bool(re.fullmatch(r"[A-Za-z]+(?:\s+[A-Za-z]+){5}",t))
        parsed=bool(t)
    elif kind=="logic":
        parsed=t in ("YES","NO")
        correct=t==target
        compliant=parsed
    else:
        try:
            if kind=="debug" and re.fullmatch(r"\[\s*(?:[+-]?\d+\s*,\s*)*[+-]?\d+\s*,?\s*\]",t):
                val=[int(n) for n in re.findall(r"[+-]?\d+",t)]
            elif type(target) is int and re.fullmatch(r"[+-]?\d+",t):
                val=int(t)
            else:
                val=json.loads(t,object_pairs_hook=one_key)
            if kind=="json":
                if type(val) is not dict or set(val)!={"result"}:
                    raise ValueError
                val=val["result"]
            parsed=type(val) is type(target) and (type(val) is int or all(type(x) is int for x in val))
            correct=parsed and val==target
            compliant=parsed
            if type(target) is int and parsed:
                off=abs(val-target)==1
                wrong_sign=val*target<0
        except (ValueError,TypeError,RecursionError):
            pass
    return np.array([parsed,correct,compliant,off,wrong_sign,"violet" in t.lower(),*shape],float)


class Blocks:
    """Dense balanced panel grid. Unusable slots carry no classifier evidence."""
    def __init__(self,panels,ids,mode):
        large=tuple(ids)==(8,)
        hashes=file(OUT.parent/("pilot5-large-index.json" if large else "pilot5-index.json"))
        ensure(hashlib.sha256(json.dumps(hashes,sort_keys=True).encode()).hexdigest()==file(LARGE if large else RECEIPT)["sha256"],"index")
        self.panels=list(panels)
        self.ids=list(ids)
        self.mode=mode
        self.shape=(len(panels),len(ids),8)
        texts=[]
        flags=[]
        good=[]
        kinds=[]
        costs=[]
        for p in panels:
            for m in ids:
                path=batch_path(m,p,mode)
                ensure(digest(path)==hashes[path.name],"changed data")
                for k,r in enumerate(file(path)["answers"]):
                    chat,temp=spec(p,k,mode)
                    ok=valid(r,chat,key(m,p,k,mode),temp,512)
                    t=IDENTITY.sub("[redacted]",r["text"]) if ok else ""
                    texts.append(t)
                    flags.append(features(t,GRID[p][k]) if ok else np.zeros(23))
                    kinds.append(GRID[p][k]["kind"])
                    good.append(ok)
                    costs.append(r["input"]+r["output"])
        self.texts=np.array(texts,dtype=object)
        self.flags=np.stack(flags)
        self.good=np.array(good)
        self.kinds=np.array(kinds)
        self.cost=np.array(costs).reshape(self.shape)
        self.labels=np.tile(np.repeat(np.arange(len(ids)),8),len(panels))


if __name__=="__main__":
    import sys
    audit("--large" in sys.argv)
