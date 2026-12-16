"""Protocol-locked audit and response-only inputs."""
from collections import Counter,defaultdict
import re,json,hashlib
import numpy as np
from .collect import (ROOT,HERE,OUT,direct,digest,file,save,MODELS,LABELS,ensure,design,path,
                      check,schedule,batch,SHARDS,STORE,spec,valid,key)
from .tasks import GRID,WORDS,TYPES,task
from mira.pilot5.evidence import IDENTITY as prior
from mira.pilot4.read import forms

IDENTITY=re.compile(prior.pattern+r"|\b(?:tinyllama|llama|danube3?|h2oai|smollm2|ibm|qwen2(?:\.5)?(?:-coder)?|liquidai|lfm2|granite)(?:[-. \w]{0,12})?\b|\b(?:1\.1|0\.5|1\.5|2|7)b\b",re.I)
INDEX=ROOT/"data/pilot6-index.json"
REPORT=ROOT/"reports/pilot6-quality.json"


def audit():
    ensure(file(OUT/"lock.json")==design(),"lock drift")
    files={"lock.json":digest(OUT/"lock.json")}
    ensure(len({" ".join(q["prompt"].lower().split()) for panel in GRID+list(WORDS.values()) for q in panel})==760,"duplicate prompt")
    sessions={}
    seeds={}
    stats=defaultdict(Counter)
    frames=defaultdict(set)
    duplicates=defaultdict(set)
    issues=[]
    times=[]
    templates={}
    for m,g,jobs in schedule(range(12)):
        if m not in templates:
            check(path(m),MODELS[m]["sha256"])
            if m==9:
                check(STORE/SHARDS[1]["file"],SHARDS[1]["sha256"])
            f=direct(OUT/f"identity-{m}.json")
            meta=file(f)
            ensure(meta["source"]==MODELS[m] and meta["build"]=="b13171-88405c1af" and meta["template"],"identity")
            templates[m]=hashlib.sha256(meta["template"].encode()).hexdigest()
            files[f.name]=digest(f)
        for p,e in jobs:
            f=batch(m,p,e)
            a=file(f)
            ensure((a["source"],a["panel"],a["env"])==(m,p,e) and len(a["answers"])==10 and
                   a["template"]==templates[m],"wrong batch")
            ensure(sessions.setdefault(a["session"],(m,g))==(m,g),"shared process across roles")
            ensure(f.name not in files,"duplicate file")
            files[f.name]=digest(f)
            group=LABELS[m]+("/assessment/" if p>=32 else "/development/")+e
            s=stats[group]
            for k,r in enumerate(a["answers"]):
                chat,temp=spec(p,k,e)
                seed=key(m,p,k)
                ensure(seeds.setdefault(seed,(m,p,k))==(m,p,k),"seed collision")
                ok=valid(r,chat,seed,temp,512)
                times.append(r["utc"])
                frames[p,e,k].add(r["rendered"])
                s.update(slots=1,valid=int(ok),input=r["input"],output=r["output"],ms=r["ms"],
                         redacted=int(bool(IDENTITY.search(r["text"]))))
                s[r["stop"]]+=1
                if not ok:
                    issues.append([m,p,e,k,r["stop"]])
                else:
                    duplicates[" ".join(r["text"].lower().split())].add(p)
    ensure(set(files)=={p.name for p in OUT.iterdir()} and len(files)==1413 and len(seeds)==8000,"grid")
    report=dict(counts=stats,passed=all(v["valid"]>=.95*v["slots"] for v in stats.values()),sessions=len(sessions),
        templates=templates,issues=issues,seeds=len(seeds),frames=Counter(map(len,frames.values())),
        first=min(times),last=max(times),reused_strings=sum(len(x)>1 for x in duplicates.values()),
        sha256=hashlib.sha256(json.dumps(files,sort_keys=True).encode()).hexdigest())
    save(INDEX,files)
    save(REPORT,report)
    print(report["passed"],len(issues),report["sessions"],report["sha256"])


class Rows:
    """Flattened input in panel, source, slot order."""
    def __init__(self,panels,ids,e):
        self.panels=list(panels)
        self.ids=list(ids)
        self.env=e
        self.shape=(len(panels),len(ids),10)
        ensure(self.ids==list(range(10)) or (self.ids==[10,11] and e=="blind" and self.panels==list(range(32,72))),"partition")
        self.y=np.tile(np.repeat([i if i<10 else -1 for i in ids],10),len(panels))
        texts=[]
        flags=[]
        costs=[]
        kinds=[]
        h=file(INDEX)
        ensure(hashlib.sha256(json.dumps(h,sort_keys=True).encode()).hexdigest()==file(REPORT)["sha256"],"index changed")
        for p in panels:
            for m in ids:
                f=batch(m,p,e)
                ensure(digest(f)==h[f.name],"modified answer")
                for k,r in enumerate(file(f)["answers"]):
                    chat,t=spec(p,k,e)
                    ok=valid(r,chat,key(m,p,k),t,512)
                    texts.append(IDENTITY.sub("[redacted]",r["text"]) if ok else "")
                    flags.append(ok)
                    costs.append(r["input"]+r["output"])
                    kinds.append(TYPES.index(task(p,k,e)["kind"]))
        self.good=np.asarray(flags)
        self.text=np.asarray(texts,dtype=object)
        self.kind=np.asarray(kinds).reshape(self.shape)
        self.cost=np.asarray(costs).reshape(self.shape)


if __name__=="__main__":
    audit()
