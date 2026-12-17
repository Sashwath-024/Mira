"""Fail closed on role, digest, protocol or grid mismatch."""
import re,json,hashlib
from collections import Counter,defaultdict
import numpy as np
from mira.pilot6.data import IDENTITY as earlier
from mira.pilot6.tasks import GRID as previous,WORDS
from .resume import design
from .collect import (ROOT,OUT,file,direct,digest,ensure,save,schedule,weight,SOURCES,
                      SIX,SHARDS,check,LABELS,batch,valid)
from .tasks import GRID,KINDS,key,spec,mode,DEV,CAL,TEST

INDEX=ROOT/"data/pilot7-index.json"
QUALITY=ROOT/"reports/pilot7-quality.json"
IDENTITY=re.compile(earlier.pattern+r"|\b(?:olmo|allenai|ai2|falcon|tiiuae|smollm|bartowski|135m|1b)(?:[-. \w]{0,12})?\b",re.I)


def audit():
    ensure(file(OUT/"lock.json")==design(),"lock changed")
    files={"lock.json":digest(OUT/"lock.json")}
    normalize=lambda s:" ".join(s.lower().split())
    tasks={normalize(q["text"]) for panel in GRID for q in panel}
    old={normalize(q["prompt"]) for panel in previous+list(WORDS.values()) for q in panel}
    ensure(len(tasks)==800 and not tasks&old,"overlap")
    seeds={key(p,k) for p in range(80) for k in range(10)}
    ensure(len(seeds)==800,"seed collision")
    stats=defaultdict(Counter)
    duplicates=defaultdict(set)
    sessions,templates={},{}
    inputs,times,issues=[],[],[]
    for m,g,panels in schedule():
        if m not in templates:
            check(weight(m),SOURCES[m]["sha256"])
            if m==9:
                check(SIX/SHARDS[1]["file"],SHARDS[1]["sha256"])
            f=direct(OUT/f"identity-{m}.json")
            a=file(f)
            ensure(a["source"]==SOURCES[m] and a["engine"]=="b13171-88405c1af" and a["template"],"identity")
            templates[m]=hashlib.sha256(a["template"].encode()).hexdigest()
            files[f.name]=digest(f)
        for p in panels:
            f=batch(m,p)
            a=file(f)
            ensure(f.name not in files and (a["m"],a["p"])==(m,p) and a["template"]==templates[m]
                   and len(a["rows"])==10,"batch mismatch")
            ensure(sessions.setdefault(a["session"],(m,g))==(m,g),"session reuse")
            files[f.name]=digest(f)
            role="dev" if p in DEV else "cal" if p in CAL else "test"
            c=stats[f"{LABELS[m]}/{role}/{mode(p)}"]
            for k,r in enumerate(a["rows"]):
                ok=valid(r,spec(p,k),key(p,k),.7,768)
                times.append(r["utc"])
                inputs.append(r["input"])
                c.update(slots=1,valid=int(ok),input=r["input"],output=r["output"],ms=r["ms"],
                         redacted=int(bool(IDENTITY.search(r["text"]))))
                c[r["stop"]]+=1
                if ok:
                    duplicates[normalize(r["text"])].add(role)
                else:
                    issues.append([m,p,k,r["stop"]])
    ensure(len(files)==1008 and set(files)=={p.name for p in OUT.iterdir()},"grid")
    report=dict(counts=stats,passed=all(v["valid"]>=.95*v["slots"] for v in stats.values()),
        first=min(times),last=max(times),max_input=max(inputs),sessions=len(sessions),templates=templates,
        issues=issues,cross_partition_strings=sum(len(x)>1 for x in duplicates.values()),
        sha256=hashlib.sha256(json.dumps(files,sort_keys=True).encode()).hexdigest())
    save(INDEX,files)
    save(QUALITY,report)
    print(report["passed"],len(issues),len(sessions),report["sha256"])


class Rows:
    def __init__(self,panels):
        ids={DEV:range(12),CAL:range(10),TEST:[*range(10),12,13,14]}[panels]
        self.shape=(len(panels),len(ids),10)
        files=file(INDEX)
        ensure(hashlib.sha256(json.dumps(files,sort_keys=True).encode()).hexdigest()==file(QUALITY)["sha256"],"index")
        text,good,cost,kind=[],[],[],[]
        for p in panels:
            for m in ids:
                f=batch(m,p)
                ensure(digest(f)==files[f.name],"modified")
                for k,r in enumerate(file(f)["rows"]):
                    ok=valid(r,spec(p,k),key(p,k),.7,768)
                    text.append(IDENTITY.sub("[redacted]",r["text"]) if ok else "")
                    good.append(ok)
                    cost.append(r["input"]+r["output"])
                    kind.append(KINDS.index(GRID[p][k]["kind"]))
        self.text=np.asarray(text,dtype=object)
        self.good=np.asarray(good)
        self.cost=np.asarray(cost).reshape(self.shape)
        self.kind=np.asarray(kind).reshape(self.shape)


if __name__=="__main__":
    audit()
