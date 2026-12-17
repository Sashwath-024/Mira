"""Pilot 7 generation only. No score access or replacement sampling."""
from contextlib import contextmanager,ExitStack
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import argparse,random,uuid,time,hashlib
from mira.pilot6.collect import (ROOT,save,file,direct,digest,MODELS as BASE,path,ensure,lock,invoke,
                                valid,SHARDS,STORE as SIX,check,server)
from .assets import STORE,HOLD
from .tasks import GRID,SEED,DEV,CAL,TEST,key,spec,SYSTEM

OUT=ROOT/"data/pilot7-v1"
HERE=Path(__file__).parent
SOURCES=BASE+HOLD
LABELS=[s["label"] for s in SOURCES]
REPAIR=ROOT/"reports/pilot7-repair.json"


def weight(m):
    return path(m) if m<12 else direct(STORE/SOURCES[m]["file"])


def design():
    ensure(file(REPAIR)["passed"] and file(REPAIR)["sha256"]==digest(ROOT/"data/pilot7-repair/attempts.json"),"repair")
    paths=[HERE/f for f in ("assets.py","tasks.py","collect.py")]+[REPAIR]
    paths.extend(ROOT/f for f in ["research/pilot7-protocol.md","mira/pilot6/collect.py","mira/pilot4/engine.py",
                                    "mira/pilot5/collect.py","configs/pilot4.json"])
    return dict(grid=GRID,systems=SYSTEM,sources=SOURCES,shard=SHARDS[1],lock=lock(paths))


def schedule():
    for panels in (list(DEV),list(CAL),*([p] for p in TEST)):
        group=panels[0]
        rng=random.Random(SEED+group)
        ids=list(range(10))
        if group==0:
            ids.extend([10,11])
        if group>=24:
            ids.extend([12,13,14])
        rng.shuffle(ids)
        for m in ids:
            yield m,group,rng.sample(panels,len(panels))


def batch(m,p):
    return direct(OUT/f"{m}-{p}.json")


@contextmanager
def engine(m):
    if m==9:
        check(SIX/SHARDS[1]["file"],SHARDS[1]["sha256"])
    with ExitStack() as stack:
        for retry in range(5):
            try:
                pair=stack.enter_context(server(SOURCES[m],weight(m)))
                break
            except RuntimeError as exc:
                if str(exc)!="Expected Vulkan device not present" or retry==4:
                    raise
                print("device preflight",m,retry+1,flush=True)
                time.sleep(8)
        yield pair


def collect(ids):
    direct(OUT).mkdir(exist_ok=True)
    save(OUT/"lock.json",design())
    for m,g,panels in schedule():
        if m not in ids:
            continue
        todo=[p for p in panels if not batch(m,p).exists()]
        if not todo:
            continue
        with engine(m) as (call,props),ThreadPoolExecutor(8) as pool:
            session=uuid.uuid4().hex
            template=props["chat_template"]
            ensure(template and props["build_info"]=="b13171-88405c1af","unconfirmed runtime")
            save(OUT/f"identity-{m}.json",dict(source=SOURCES[m],template=template,engine=props["build_info"]))
            for p in todo:
                def ask(k):
                    chat=spec(p,k)
                    row=invoke(call,chat,key(p,k),.7,768)
                    valid(row,chat,key(p,k),.7,768)
                    return row
                result=list(pool.map(ask,range(10)))
                save(batch(m,p),dict(m=m,p=p,session=session,rows=result,template=hashlib.sha256(template.encode()).hexdigest()))
        print(g,m,len(todo),flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("ids",nargs="*",type=int)
    args=parser.parse_args()
    collect(args.ids or range(15))
