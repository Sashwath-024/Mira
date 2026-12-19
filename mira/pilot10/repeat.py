"""Fresh processes and fresh seeds using locked Pilot 10 settings."""
import random,uuid
from concurrent.futures import ThreadPoolExecutor
from . import qwen,oss
from .collect import (ROOT,HERE,OUT,ALL,PS,OPTIONS,engine,server,STORE,ensure,save,file,direct,lock,digest,
                      invoke,chat,key,CAP)
DEST=ROOT/"data/pilot10-repeat"


def design():
    return lock([HERE/n for n in ("repeat.py","evaluate.py","gallery.py","oss.py","qwen.py","expand.py","collect.py")]
                +[ROOT/n for n in ("research/pilot10-repeat.md","reports/pilot10.json","reports/pilot10-both.json",
                    "reports/pilot10-ranking.json","reports/pilot8.json")])


def main():
    direct(DEST).mkdir(exist_ok=True)
    save(DEST/"lock.json",design())
    rng=random.Random(102944)
    defaults=OPTIONS.copy()
    for m in rng.sample(range(11),11)+[11,13,12]:
        extra=m>=12
        panels=oss.PANELS if extra else PS
        todo=[p for p in rng.sample(list(panels),len(panels)) if not direct(DEST/f"{m}-{p}.json").exists()]
        if not todo:
            continue
        source=OUT
        if extra:
            mod=oss if m==12 else qwen
            source=oss.OSS if m==12 else qwen.DEST
            OPTIONS[:]=defaults
            if m==12:
                oss.configure()
            else:
                OPTIONS[OPTIONS.index("-np")+1]="1"
                OPTIONS[OPTIONS.index("-c")+1]="2048"
                OPTIONS.extend(["--chat-template-kwargs",'{"enable_thinking":false}'])
            ensure(OPTIONS==file(source/"lock.json")["options"],"options")
            src=mod.SRC
            ctx=server(src,mod.PATH)
        else:
            if m==11:
                OPTIONS[OPTIONS.index("-np")+1]="2"
                OPTIONS[OPTIONS.index("-c")+1]="4096"
            src=ALL[m]
            ctx=engine(m) if m<10 else server(src,direct(STORE/src["file"]))
        with ctx as (call,props),ThreadPoolExecutor(8) as pool:
            identity=dict(source=src,build=props["build_info"],template=props["chat_template"])
            ensure(identity==file(source/("identity.json" if extra else f"identity-{m}.json")),"identity")
            session=uuid.uuid4().hex
            for p in todo:
                def ask(k):
                    return invoke(call,chat(p,k),key(p,k,6),.7,CAP)
                rows=([mod.ask(call,chat(p,k),key(p,k,6))[0] for k in oss.slots(p)] if extra
                      else list(pool.map(ask,range(8))))
                save(DEST/f"{m}-{p}.json",dict(m=m,p=p,session=session,rows=rows))
        print(m,flush=True)


if __name__=="__main__":
    main()
