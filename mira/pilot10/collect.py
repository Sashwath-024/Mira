"""Frozen question policy, independent local draw."""
import random,uuid
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from mira.pilot9.collect import (ALL,PS,ROOT,engine,server,STORE,ensure,save,file,direct,lock,invoke,valid,chat,key,CAP,OUT as NINE)
from mira.pilot4.engine import OPTIONS
from mira.pilot8.collect import digest

HERE=Path(__file__).parent
OUT=ROOT/"data/pilot10-v1"


def design():
    return lock([HERE/"collect.py",HERE/"rank.py",ROOT/"research/pilot10-protocol.md",
                 ROOT/"reports/pilot10-ranking.json",ROOT/"reports/pilot8.json",
                 ROOT/"mira/pilot8/features.py",ROOT/"mira/pilot8/tasks.py",ROOT/"mira/pilot4/engine.py",
                 ROOT/"mira/pilot5/collect.py",ROOT/"mira/pilot9/collect.py"])


def main():
    direct(OUT).mkdir(exist_ok=True)
    save(OUT/"lock.json",design())
    rng=random.Random(102943)
    for m in rng.sample(range(11),11)+[11]:
        todo=[p for p in rng.sample(list(PS),32) if not direct(OUT/f"{m}-{p}.json").exists()]
        if not todo:
            continue
        if m==11:
            OPTIONS[OPTIONS.index("-np")+1]="2"
            OPTIONS[OPTIONS.index("-c")+1]="4096"
        src=ALL[m]
        ctx=engine(m) if m<10 else server(src,direct(STORE/src["file"]))
        with ctx as (call,props),ThreadPoolExecutor(8) as pool:
            identity=dict(source=src,build=props["build_info"],template=props["chat_template"])
            ensure(identity==file(NINE/f"identity-{m}.json"),"changed deployment")
            save(OUT/f"identity-{m}.json",identity)
            session=uuid.uuid4().hex
            for p in todo:
                def ask(k):
                    return invoke(call,chat(p,k),key(p,k,5),.7,CAP)
                save(OUT/f"{m}-{p}.json",dict(m=m,p=p,session=session,rows=list(pool.map(ask,range(8)))))
        print(m,flush=True)


if __name__=="__main__":
    main()
