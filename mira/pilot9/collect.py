"""One fresh independent query draw. References remain unchanged."""
import random,uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from mira.pilot8.collect import (ROOT,OUT as OLD,engine,invoke,valid,save,file,direct,ensure,lock,
                                LABELS,SOURCES,key,chat,PHASES,CAP)
from mira.pilot4.engine import server
from .assets import NEW,STORE

HERE=Path(__file__).parent
OUT=ROOT/"data/pilot9-v1"
ALL=SOURCES[:10]+NEW
PS=PHASES["assess"]


def design():
    return lock([HERE/"collect.py",HERE/"assets.py",ROOT/"research/pilot9-protocol.md",
                 ROOT/"reports/pilot8.json",ROOT/"mira/pilot8/model.py",ROOT/"mira/pilot8/features.py",
                 ROOT/"mira/pilot8/tasks.py",ROOT/"mira/pilot4/engine.py",ROOT/"mira/pilot5/collect.py"])


def main():
    direct(OUT).mkdir(exist_ok=True)
    save(OUT/"lock.json",design())
    rng=random.Random(92133)
    for m in rng.sample(range(10),10)+[10,11]:
        todo=[p for p in rng.sample(list(PS),32) if not direct(OUT/f"{m}-{p}.json").exists()]
        if not todo:
            continue
        src=ALL[m]
        ctx=engine(m) if m<10 else server(src,direct(STORE/src["file"]))
        with ctx as (call,props),ThreadPoolExecutor(8) as pool:
            identity=dict(source=src,build=props["build_info"],template=props["chat_template"])
            ensure(identity["build"]=="b13171-88405c1af" and identity["template"],"identity")
            if m<10:
                ensure(identity==file(OLD/f"identity-{m}.json"),"known drift")
            save(OUT/f"identity-{m}.json",identity)
            session=uuid.uuid4().hex
            for p in todo:
                def ask(k):
                    return invoke(call,chat(p,k),key(p,k,4),.8,CAP)
                save(OUT/f"{m}-{p}.json",dict(m=m,p=p,session=session,rows=list(pool.map(ask,range(8)))))
        print(m,flush=True)


if __name__=="__main__":
    main()
