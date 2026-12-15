"""Pilot 6. Fresh context per answer, restart at every assessment panel."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager,ExitStack
import hashlib
import random
import time
import uuid
from pathlib import Path
from mira.pilot5.collect import (ROOT,SOURCES,invoke,valid,ensure,lock,save,file,direct,digest,location,TARGET)
from mira.pilot4.engine import server
from .assets import SHARDS,TINY,STORE,check
from .danube import DANUBE
from .tasks import SEED,FIT,DEV,CAL,TEST,variants,spec,key,GRID,WORDS

MODELS=SOURCES+[SHARDS[0],TINY,DANUBE]
LABELS=[s["label"] for s in MODELS]
OUT=ROOT/"data/pilot6-v1"
HERE=Path(__file__).parent


def path(m):
    return location(m) if m<8 else TARGET if m==8 else STORE/MODELS[m]["file"]


def design():
    paths=[HERE/f for f in ("assets.py","danube.py","collect.py","tasks.py")]
    paths += [ROOT/f for f in ("research/pilot6-protocol.md","mira/pilot4/engine.py","mira/pilot5/collect.py",
                              "mira/pilot5/tasks.py","configs/pilot4.json","catalogue/pilot4.json")]
    return dict(sources=MODELS,second=SHARDS[1],hashes=lock(paths),grid=GRID,words={str(k):v for k,v in WORDS.items()})


def schedule(ids):
    for panels in [list(FIT),list(DEV),list(CAL)]+[[p] for p in TEST]:
        p0=panels[0]
        for m in random.Random(SEED*9+p0).sample(range(12),12):
            if m not in ids or (m>=10 and p0<32):
                continue
            jobs=[(p,e) for p in panels for e in (["blind"] if m>=10 else variants(p))]
            random.Random(SEED+p0*113+m).shuffle(jobs)
            yield m,p0,jobs


def batch(m,p,e):
    return direct(OUT/f"{m}-{p}-{e}.json")


@contextmanager
def runtime(m):
    if m==9:
        check(STORE/SHARDS[1]["file"],SHARDS[1]["sha256"])
    with ExitStack() as stack:
        for retry in range(4):
            try:
                pair=stack.enter_context(server(MODELS[m],path(m)))
                break
            except RuntimeError as exc:
                if str(exc)!="Expected Vulkan device not present" or retry==3:
                    raise
                print("Preflight device recheck",m,retry+1,flush=True)
                time.sleep(8)
        yield pair


def main(ids):
    direct(OUT).mkdir(exist_ok=True)
    save(OUT/"lock.json",design())
    for m,p0,jobs in schedule(ids):
        todo=[(p,e) for p,e in jobs if not batch(m,p,e).exists()]
        if not todo:
            continue
        with runtime(m) as (call,props),ThreadPoolExecutor(8) as pool:
            session=uuid.uuid4().hex
            template=props["chat_template"]
            ensure(props["build_info"]=="b13171-88405c1af" and template,"engine")
            save(OUT/f"identity-{m}.json",dict(source=MODELS[m],template=template,build=props["build_info"]))
            for p,e in todo:
                def ask(k):
                    chat,t=spec(p,k,e)
                    a=invoke(call,chat,key(m,p,k),t,512)
                    valid(a,chat,key(m,p,k),t,512)
                    return a
                answers=list(pool.map(ask,range(10)))
                save(batch(m,p,e),dict(session=session,source=m,panel=p,env=e,answers=answers,
                                      template=hashlib.sha256(template.encode()).hexdigest()))
        print(p0,m,len(todo),flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("models",type=int,choices=range(12),nargs="+")
    main(parser.parse_args().models)
