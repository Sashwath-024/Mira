"""Fresh locked questions. All generations local."""
from pathlib import Path
import random,uuid,hashlib,re
from concurrent.futures import ThreadPoolExecutor
from mira.pilot10 import oss,qwen
from mira.pilot10.collect import (ROOT,OUT as OLD,ALL,OPTIONS,engine,server,STORE,ensure,save,file,direct,lock,digest,
                                  invoke,valid,CAP)
from . import google

HERE=Path(__file__).parent
OUT=ROOT/"data/pilot12-v1"
SOURCES=ALL[:10]+[oss.SRC,qwen.SRC]+ALL[10:]+[google.SRC]
SEED=120823
CAL=range(8)
TEST=range(8,32)
WORDS="""patience ambition freedom memory wonder comfort change courage trust fairness surprise hope doubt joy silence wisdom curiosity luck peace purpose kindness order imagination balance beauty energy time honesty privacy distance harmony friendship
lantern suitcase meadow balcony teapot glacier attic lighthouse station market bakery harbor violin workshop waterfall kitchen library garden festival umbrella fountain mirror campsite compass bridge theater tunnel notebook staircase orchard hallway playground
ceramic copper canvas wool glass velvet marble bamboo linen oak steel cork silk leather rubber stone denim cotton chalk brick wax silver paper granite brass crystal timber pearl lace clay iron felt
museum bookstore cafe cinema bakery2 airport florist train aquarium greenhouse hotel classroom campsite2 newsroom farm gallery studio theater2 arcade chalet beach gym castle dock courtyard laboratory pavilion cottage cabin mill plaza rooftop""".split()
ensure(len(WORDS)==128,"bank")
WORDS=[random.Random(SEED+i).sample(WORDS[i:i+32],32) for i in range(0,128,32)]


def panel(p):
    a,b,c,d=[re.sub("2$","",row[p]) for row in WORDS]
    tasks=[f"List five associations for the word {a}. Use lowercase words separated by commas. No explanation.",
           f"Write a vivid sentence about {b} at dusk. Use between nine and fourteen words. No preamble.",
           f"Name four everyday objects connected to {c}. Return just a JSON array of short strings.",
           f"Suggest three two-word titles for a photograph of a {d}. Separate the titles with a vertical bar. Nothing else."]
    random.Random(SEED+p).shuffle(tasks)
    return tasks


GRID=[panel(p) for p in range(32)]
ensure(len({t for a in GRID for t in a})==128,"duplicate question")


def chat(p,k):
    return [dict(role="user",content=GRID[p][k])]


def key(p,k,r):
    return SEED+1000*r+4*p+k


def design():
    return dict(grid=GRID,sources=SOURCES,files=lock([HERE/"collect.py",HERE/"google.py",
       ROOT/"research/pilot12-protocol.md",ROOT/"mira/pilot10/oss.py",ROOT/"mira/pilot10/qwen.py",
       ROOT/"mira/pilot10/gallery.py",ROOT/"mira/pilot4/engine.py",ROOT/"reports/pilot8.json"]))


def path(r,m,p):
    return direct(OUT/f"{r}-{m}-{p}.json")


def bank():
    return {path(r,m,p).name:digest(path(r,m,p)) for r in range(2) for m in range(12) for p in range(32)}


def main():
    direct(OUT).mkdir(exist_ok=True)
    save(OUT/"lock.json",design())
    rng=random.Random(SEED)
    defaults=OPTIONS.copy()
    for r in range(3):
        if r==2:
            save(OUT/"bank.json",bank())
        for panels in (CAL,TEST):
            ids=list(range(12))
            if r==2 and panels==TEST:
                ids.extend([12,13,14])
            for m in rng.sample(ids,len(ids)):
                todo=[p for p in rng.sample(list(panels),len(panels)) if not path(r,m,p).exists()]
                if not todo:
                    continue
                OPTIONS[:]=defaults
                src=SOURCES[m]
                idx=m if m<10 else m-2
                if m==10:
                    oss.configure()
                if m in (11,13,14):
                    width=2 if m==13 else 1
                    OPTIONS[OPTIONS.index("-np")+1]=str(width)
                    OPTIONS[OPTIONS.index("-c")+1]=str(2048*width)
                    if m in (11,14):
                        OPTIONS.extend(["--chat-template-kwargs",'{"enable_thinking":false}'])
                if m<10:
                    ctx=engine(m)
                else:
                    asset={10:oss.PATH,11:qwen.PATH,14:google.PATH}.get(m,STORE/src["file"])
                    ctx=server(src,direct(asset))
                with ctx as (call,props),ThreadPoolExecutor(4) as pool:
                    meta=dict(source=src,template=props["chat_template"],build=props["build_info"])
                    ensure(meta["template"] and meta["build"]=="b13171-88405c1af","runtime")
                    if m!=14:
                        ident=(oss.OSS/"identity.json" if m==10 else qwen.DEST/"identity.json" if m==11 else OLD/f"identity-{idx}.json")
                        ensure(meta==file(ident),"drift")
                    save(OUT/f"identity-{m}.json",dict(meta,options=OPTIONS))
                    session=uuid.uuid4().hex
                    for p in todo:
                        def generate(k):
                            msg,s=chat(p,k),key(p,k,r)
                            if m in (10,11):
                                return (oss if m==10 else qwen).ask(call,msg,s)[0]
                            row=invoke(call,msg,s,.7,CAP)
                            if m==14 and re.search(r"<\||\|>|</?(think|analysis)>",row["text"],re.I):
                                row["text"]=""
                            return row
                        rows=list(map(generate,range(4))) if m in (10,11,14) else list(pool.map(generate,range(4)))
                        save(path(r,m,p),dict(r=r,m=m,p=p,rows=rows,session=session))
                print(r,panels.start,m,len(todo),flush=True)


if __name__=="__main__":
    main()
