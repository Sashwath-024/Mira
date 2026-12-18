"""Verify data provenance without exposing generated text in reports."""
from collections import Counter,defaultdict
import hashlib,json
from mira.pilot7.collect import weight,check,SIX,SHARDS
from mira.pilot7.data import IDENTITY
from mira.pilot7.tasks import GRID as OLD
from .collect import (ROOT,OUT,REPORT,LABELS,SOURCES,CAP,PHASES,GRID,digest,bank,design,batch,schedule,
                      unknowns,file,save,direct,ensure,valid,key,chat)
from .screen import OUT as SCREEN,request
from mira.pilot7.frozen import Frozen

QUALITY=ROOT/"reports/pilot8-quality.json"
INDEX=ROOT/"data/pilot8-index.json"


def screen():
    f=Frozen()
    totals=[Counter() for _ in range(8)]
    for i,h in file(REPORT)["files"].items():
        ensure(digest(SCREEN/i)==h,"screen drift")
        rows=file(SCREEN/i)["rows"]
        for j,r in rows.items():
            v,k=divmod(int(j),8)
            ok=valid(r,request(v,k),816030+v,.7,CAP)
            t=IDENTITY.sub("[redacted]",r["text"]) if ok else ""
            totals[k].update(valid=int(ok),empty=int(ok and f.vec.transform([t]).nnz==0),
                             chars=len(t),tokens=r["input"]+r["output"])
    save(ROOT/"reports/pilot8-factorial.json",totals)
    print(totals)


def audit():
    ensure(file(OUT/"lock.json")==design() and file(OUT/"bank.json")==bank(),"lock")
    hashes={n:digest(OUT/n) for n in ("lock.json","bank.json")}
    roles,templates,seeds={},{},{}
    times=defaultdict(list)
    counts=defaultdict(Counter)
    repeats=defaultdict(set)
    collisions=defaultdict(list)
    norm=lambda x:" ".join(x.casefold().split())
    prompts={norm(q["question"].split("\n\n",1)[1]) for panel in GRID for q in panel}
    ensure(len(prompts)==480 and not prompts&{norm(q["text"]) for a in OLD for q in a},"overlap")
    for r,phase,m,ps in schedule():
        if m not in templates:
            check(weight(m),SOURCES[m]["sha256"])
            if m==9:
                check(SIX/SHARDS[1]["file"],SHARDS[1]["sha256"])
            path=direct(OUT/f"identity-{m}.json")
            a=file(path)
            ensure(a["source"]==SOURCES[m] and a["build"]=="b13171-88405c1af" and a["template"],"identity")
            templates[m]=hashlib.sha256(a["template"].encode()).hexdigest()
            hashes[path.name]=digest(path)
        c=counts[f"{LABELS[m]}/{phase}/{r}"]
        for p in ps:
            path=batch(r,m,p)
            a=file(path)
            ensure((a["m"],a["p"],a["r"])==(m,p,r) and a["template"]==templates[m] and
                   len(a["rows"])==8 and path.name not in hashes,"batch")
            hashes[path.name]=digest(path)
            ensure(roles.setdefault(a["session"],(r,phase,m))==(r,phase,m),"shared process")
            for k,row in enumerate(a["rows"]):
                s=key(p,k,r)
                ensure(seeds.setdefault(s,(p,k,r))==(p,k,r),"seed")
                ok=valid(row,chat(p,k),s,.7,CAP)
                times[r].append(row["utc"])
                c.update(slots=1,valid=int(ok),redactions=int(bool(IDENTITY.search(row["text"]))),
                         input=row["input"],output=row["output"],ms=row["ms"])
                c[row["stop"]]+=1
                if ok:
                    text=norm(IDENTITY.sub("[redacted]",row["text"]))
                    repeats[text].add(phase)
                    if m<10:
                        collisions[p,k,r].append(text)
    ensure(max(times[0]+times[1])<min(times[2]),"query order")
    ensure(len(seeds)==1440 and len(hashes)==1812+33*len(unknowns()) and
           set(hashes)=={p.name for p in OUT.iterdir()},"membership")
    failed=[k for k,c in counts.items() if c["valid"]<.95*c["slots"]]
    h=hashlib.sha256(json.dumps(hashes,sort_keys=True).encode()).hexdigest()
    result=dict(counts=counts,failed=failed,passed=not failed,sha256=h,sessions=len(roles),templates=templates,
        shared_strings=sum(len(ph)>1 for ph in repeats.values()),
        duplicate_cells=sum(len(v)>len(set(v)) for v in collisions.values()),cells=len(collisions),
        first=min(times[0]),last=max(times[2]),bank=file(OUT/"bank.json")["sha256"])
    save(INDEX,hashes)
    save(QUALITY,result)
    print(h,failed,len(roles))


if __name__=="__main__":
    screen()
    audit()
