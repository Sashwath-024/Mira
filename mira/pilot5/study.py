"""Prospective paired collection. Disjoint runtime sessions by split and assessment panel."""
import random
from .collect import (HERE,ROOT,DATA,REPAIR,direct,file,digest,save,ensure,uuid,lock,runtime,groups,
                      SOURCES,check,replay,ThreadPoolExecutor,invoke,hashlib)
from .tasks import GRID,SEED,modes,spec,key,FIT,DEV,CAL,TEST

OUT=ROOT/"data/pilot5-v1"


def repaired():
    old=file(ROOT/"reports/pilot5-repair.json")
    ensure(old["hashes"]=={p.name:digest(p) for p in REPAIR.glob("*.json")},"repair hashes")
    ensure(all(digest(ROOT/name)==h for name,h in file(REPAIR/"lock.json").items()),"repair source drift")
    seen={}
    scores={}
    seeds=set()
    from .collect import seed
    for m in range(8):
        template=hashlib.sha256(file(DATA/f"source-{m}.json")["template"].encode()).hexdigest()
        for e,p,cells in groups(m):
            batch=file(REPAIR/f"{m}-{e}-{p}.json")
            ensure(template==batch["template"] and seen.setdefault(batch["session"],m)==m,"repair identity")
            for c,stored in zip(cells,batch["answers"],strict=True):
                ensure(len(stored)==(2 if e=="native" else 1),"arm count")
                for v,ok in enumerate(replay(c,e,stored=stored)):
                    value=(e,seed(*c,v))
                    ensure(value not in seeds,"collision")
                    seeds.add(value)
                    scores.setdefault(SOURCES[m]["label"]+"/"+e,[]).append(ok)
    ensure(len(seeds)==768 and old["scores"]=={k:[sum(v),len(v)] for k,v in scores.items()},"repair mismatch")
    ensure(old["passed"] and all(sum(v)>=len(v)*.95 for v in scores.values()),"repair failed")


def manifest():
    paths=[HERE/name for name in ("large.py","tasks.py","study.py","collect.py")]
    paths.extend([ROOT/"research/pilot5-protocol.md",ROOT/"catalogue/pilot4.json",
                  ROOT/"mira/pilot4/engine.py",ROOT/"configs/pilot4.json",ROOT/"reports/pilot5-repair.json"])
    return dict(files=lock(paths),sources=SOURCES,tasks=GRID)


def schedule(large=False):
    rng=random.Random(SEED)
    for panels in [list(FIT),list(DEV),list(CAL)]+[[p] for p in TEST]:
        ids=list(range(8))
        rng.shuffle(ids)
        if large:
            if panels[0] not in TEST:
                continue
            ids=[8]
        for m in ids:
            jobs=[(p,e) for p in panels for e in (modes(p) if m<8 else ("base","new"))]
            rng.shuffle(jobs)
            yield m,panels[0],jobs


def batch_path(m,p,e):
    return direct(OUT/f"{m}-{p}-{e}.json")


def collect(large=False):
    repaired()
    direct(OUT).mkdir(exist_ok=True)
    save(OUT/"lock.json",manifest())
    for m,group,jobs in schedule(large):
        pending=[(p,e) for p,e in jobs if not batch_path(m,p,e).exists()]
        if not pending:
            continue
        with runtime(m) as (call,props),ThreadPoolExecutor(8) as pool:
            template=check(props)
            session=uuid.uuid4().hex
            for p,e in pending:
                def ask(k):
                    chat,temp=spec(p,k,e)
                    return invoke(call,chat,key(m,p,k,e),temp,512)
                answers=list(pool.map(ask,range(8)))
                save(batch_path(m,p,e),dict(m=m,p=p,e=e,session=session,template=template,answers=answers))
        print(group,m,len(pending),flush=True)


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--large",action="store_true")
    collect(parser.parse_args().large)
