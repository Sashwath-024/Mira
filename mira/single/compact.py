"""One-message private probe. Fresh process and seed per source and draw."""
import random,uuid
from pathlib import Path
from mira.pilot10 import oss,qwen
from mira.pilot10.collect import (ROOT,OUT,ALL,OPTIONS,engine,server,STORE,ensure,save,file,direct,lock,digest,
                                  invoke,valid,CAP)
from mira.pilot10.repeat import DEST as PREVIOUS
HERE=Path(__file__).parent
DEST=ROOT/"data/single-compact"
MESSAGE=[dict(role="user",content=(HERE/"compact.txt").read_text(encoding="utf8").strip())]
SOURCES=ALL[:10]+[oss.SRC,qwen.SRC]+ALL[10:]


def path(r,m):
    return direct(DEST/f"{r}-{m}.json")


def design():
    return lock([HERE/"compact.py",HERE/"compact.txt",ROOT/"research/single-compact.md",ROOT/"mira/pilot10/oss.py",
        ROOT/"mira/pilot10/qwen.py",ROOT/"mira/pilot4/engine.py",ROOT/"mira/pilot5/collect.py"])


def bank():
    return {path(r,m).name:digest(path(r,m)) for r in (0,1) for m in range(12)}


def main():
    import http.client
    from .resume import SlowLocal
    http.client.HTTPConnection=SlowLocal
    direct(DEST).mkdir(exist_ok=True)
    save(DEST/"lock.json",design())
    defaults=OPTIONS.copy()
    rng=random.Random(130719)
    for r in range(3):
        if r==2:
            save(DEST/"bank.json",bank())
        for m in rng.sample(range(14 if r==2 else 12),14 if r==2 else 12):
            if path(r,m).exists():
                continue
            OPTIONS[:]=defaults
            src=SOURCES[m]
            if m==10:
                oss.configure()
            if m in (11,13):
                width=2 if m==13 else 1
                OPTIONS[OPTIONS.index("-np")+1]=str(width)
                OPTIONS[OPTIONS.index("-c")+1]=str(2048*width)
                if m==11:
                    OPTIONS.extend(["--chat-template-kwargs",'{"enable_thinking":false}'])
            target={10:oss.PATH,11:qwen.PATH}.get(m,STORE/src["file"])
            ctx=engine(m) if m<10 else server(src,direct(target))
            with ctx as (call,props):
                identity=dict(source=src,build=props["build_info"],template=props["chat_template"])
                prior=oss.OSS/"identity.json" if m==10 else qwen.DEST/"identity.json" if m==11 else OUT/f"identity-{m if m<10 else m-2}.json"
                ensure(file(prior)==identity,"deployment drift")
                seed=130750+r
                a=(oss if m==10 else qwen).ask(call,MESSAGE,seed)[0] if m in (10,11) else invoke(call,MESSAGE,seed,.7,CAP)
                valid(a,MESSAGE,seed,.7,CAP)
                save(path(r,m),dict(r=r,m=m,row=a,session=uuid.uuid4().hex,identity=identity))
            print(r,m,flush=True)


if __name__=="__main__":
    main()
