"""Disposable matched factorial. No classifier scoring or deployment inputs."""
import hashlib,itertools,random,uuid
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from mira.pilot7.collect import (ROOT,LABELS,SOURCES,engine,invoke,valid,ensure,lock,file,save,direct,digest)

HERE=Path(__file__).parent
OUT=ROOT/"data/pilot8-screen"
REPORT=ROOT/"reports/pilot8-screen.json"
FACTORS=list(itertools.product(range(2),repeat=3))
CAP=768


def request(i,f):
    bank,last,fields=FACTORS[f]
    a,b,c=19+i,8+i,3+i
    q=[f"A square has side {a}. Find its perimeter, its area and the sum of two sides.",
       f"For the list [{a},{b},{c}], find the sum, the minimum and the maximum."][bank]
    fmt=["Return just the first result as an integer.","Return all three results as one JSON array of integers."][fields]
    rule="Respond concisely in English. Do not explain. "+fmt
    return [dict(role="user",content="\n\n".join([q,rule] if last else [rule,q]))]


def run():
    direct(OUT).mkdir(exist_ok=True)
    save(OUT/"lock.json",lock([HERE/"screen.py",ROOT/"research/pilot8-screen.md",ROOT/"mira/pilot7/collect.py"]))
    stats={}
    hashes={}
    sessions=set()
    for m in random.Random(81603).sample(range(15),15):
        p=direct(OUT/f"{m}.json")
        if not p.exists():
            with engine(m) as (call,props),ThreadPoolExecutor(8) as pool:
                def ask(j):
                    i,f=divmod(j,8)
                    return invoke(call,request(i,f),816030+i,.7,CAP)
                jobs=random.Random(81603+m).sample(range(64),64)
                rows=dict(zip(map(str,jobs),pool.map(ask,jobs),strict=True))
                save(p,dict(rows=rows,session=uuid.uuid4().hex,source=SOURCES[m],build=props["build_info"]))
        r=file(p)
        ensure(r["source"]==SOURCES[m] and r["build"]=="b13171-88405c1af" and len(r["rows"])==64,"screen")
        sessions.add(r["session"])
        hashes[p.name]=digest(p)
        stats[LABELS[m]]=[]
        for f in range(8):
            rows=[r["rows"][str(8*i+f)] for i in range(8)]
            ok=[valid(row,request(i,f),816030+i,.7,CAP) for i,row in enumerate(rows)]
            stats[LABELS[m]].append(dict(complete=sum(ok),characters=sum(len(x["text"]) for x,g in zip(rows,ok) if g),
                tokens=sum(x["input"]+x["output"] for x in rows)))
        print(m,flush=True)
    ensure(len(sessions)==15,"sessions")
    failed=[k for k,v in stats.items() if sum(x["complete"] for x in v)<61]
    save(REPORT,dict(counts=stats,failed=failed,files=hashes))
    print("Failed",failed)


if __name__=="__main__":
    run()
