"""Matched reference and probe generation. Persist entire bank before queries."""
from concurrent.futures import ThreadPoolExecutor
import random,uuid,hashlib,json
from .screen import (ROOT,HERE,REPORT,LABELS,SOURCES,engine,invoke,valid,ensure,lock,file,save,direct,digest,CAP)
from .tasks import SEED,PHASES,GRID,key,chat

OUT=ROOT/"data/pilot8-v1"


def unknowns():
    failed=file(REPORT)["failed"]
    ensure(not set(failed)&set(LABELS[:10]),"known screen failed")
    return [i for i in range(10,15) if LABELS[i] not in failed]


def design():
    paths=[HERE/name for name in ("screen.py","tasks.py","collect.py")]
    paths+=[ROOT/name for name in ("research/pilot8-protocol.md","mira/pilot7/collect.py",
            "mira/pilot4/engine.py","mira/pilot5/collect.py","configs/pilot4.json")]
    return dict(lock=lock(paths+[REPORT]),grid=GRID,sources=SOURCES,stress=unknowns(),cap=CAP)


def schedule():
    rng=random.Random(SEED)
    for r in range(3):
        for phase,panels in PHASES.items():
            ids=list(range(10))
            if phase=="assess" and r==2:
                ids.extend(unknowns())
            for m in rng.sample(ids,len(ids)):
                yield r,phase,m,rng.sample(list(panels),len(panels))


def batch(r,m,p):
    return direct(OUT/f"{r}-{m}-{p}.json")


def bank():
    hashes={batch(r,m,p).name:digest(batch(r,m,p)) for r in range(2) for m in range(10) for p in range(60)}
    return dict(files=hashes,sha256=hashlib.sha256(json.dumps(hashes,sort_keys=True).encode()).hexdigest())


def main():
    direct(OUT).mkdir(exist_ok=True)
    save(OUT/"lock.json",design())
    frozen=False
    for r,phase,m,panels in schedule():
        if r==2 and not frozen:
            save(OUT/"bank.json",bank())
            frozen=True
        todo=[p for p in panels if not batch(r,m,p).exists()]
        if not todo:
            continue
        with engine(m) as (call,props),ThreadPoolExecutor(8) as pool:
            ensure(props["build_info"]=="b13171-88405c1af" and props["chat_template"],"runtime")
            template=hashlib.sha256(props["chat_template"].encode()).hexdigest()
            save(OUT/f"identity-{m}.json",dict(source=SOURCES[m],build=props["build_info"],template=props["chat_template"]))
            session=uuid.uuid4().hex
            for p in todo:
                def ask(k):
                    row=invoke(call,chat(p,k),key(p,k,r),.7,CAP)
                    valid(row,chat(p,k),key(p,k,r),.7,CAP)
                    return row
                rows=list(pool.map(ask,range(8)))
                save(batch(r,m,p),dict(session=session,m=m,p=p,r=r,template=template,rows=rows))
        print(r,phase,m,len(todo),flush=True)


if __name__=="__main__":
    main()
