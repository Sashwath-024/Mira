"""Isolated local research collection. Retain all stops and validate returned settings."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
import time,json,uuid,hashlib,subprocess
from pathlib import Path
from mira.storage import direct,atomic_text
from mira.pilot4.collect import prompts,seed,C,ROOT,digest,panels,MODELS,location,validate,design,DATA
from mira.pilot4.engine import server
from mira.pilot4.read import ensure
from .large import SOURCE,TARGET

HERE=Path(__file__).parent
REPAIR=ROOT/"data/pilot5-repair"
SOURCES=MODELS+[SOURCE]


def file(name):
    return json.loads(direct(name).read_text(encoding="utf8"))


def lock(paths):
    ensure(not subprocess.call(["git","diff","--quiet","HEAD","--",*map(str,paths)],cwd=ROOT),"lock changed")
    return {p.relative_to(ROOT).as_posix():digest(p) for p in paths}


def save(path,value):
    path=direct(path)
    if path.exists():
        ensure(file(path)==value,"record drift")
    else:
        atomic_text(path,json.dumps(value,sort_keys=True,ensure_ascii=False))


def folded(chat):
    return [dict(role="user",content=chat[0]["content"]+"\n\n"+chat[1]["content"])]


def invoke(call,chat,key,temp,cap):
    rendered=call("apply-template",dict(messages=chat))["prompt"]
    ensure(all(x["content"] in rendered for x in chat),"missing prompt")
    cfg=dict(C["settings"],temperature=temp,n_predict=cap,seed=key,prompt=rendered)
    start=time.monotonic()
    r=call("completion",cfg)
    return dict(utc=datetime.now(timezone.utc).isoformat(),ms=round(1000*(time.monotonic()-start)),
        chat=chat,rendered=rendered,settings=r["generation_settings"],text=r["content"],
        stop=r["stop_type"],overflow=r["truncated"],input=r["tokens_evaluated"],output=r["tokens_predicted"])


def valid(a,chat,key,temp,cap):
    cfg=a["settings"]
    ensure(a["chat"]==chat and all(x["content"] in a["rendered"] for x in chat),"chat")
    ensure(cfg["seed"]==key and cfg["n_predict"]==cap and 0<a["input"] and 0<=a["output"]<=cap,"budget")
    for k in ("temperature","top_p","min_p","top_k","repeat_penalty"):
        ensure(abs(cfg[k]-(temp if k=="temperature" else C["settings"][k]))<1e-5,"sampler")
    ensure([x.replace("temperature","temp") for x in cfg["samplers"]]==["temp","top_p"],"order")
    return a["stop"]=="eos" and not a["overflow"] and bool(a["text"].strip())


def runtime(m):
    return server(SOURCES[m],location(m) if m<8 else TARGET)


def check(props):
    ensure(props["build_info"]=="b13171-88405c1af" and props["chat_template"],"runtime")
    return hashlib.sha256(props["chat_template"].encode()).hexdigest()


def groups(m):
    for e in (["native","plain"] if m==3 else ["plain"]):
        for p in panels(e):
            yield e,p,[(m,p,k,r) for r in range(2 if e=="native" else 1) for k in range(8)]


def replay(cell,e,call=None,stored=None):
    m,p,k,r=cell
    history=None
    result=[]
    for v in range(2 if e=="native" else 1):
        chat=prompts(p,k,v,e,history)
        if e=="plain":
            chat=folded(chat)
        key=seed(*cell,v)
        a=invoke(call,chat,key,.7,768) if call else stored[v]
        ok=valid(a,chat,key,.7,768)
        history=a["text"] if ok else "[No completed answer]"
        result.append(a if call else int(ok))
    return result


def repair():
    direct(REPAIR).mkdir(exist_ok=True)
    paths=[HERE/"collect.py",HERE/"large.py",ROOT/"research/pilot5-repair.md"]
    ensure(file(DATA/"design.json")==design(),"Pilot 4 drift")
    save(REPAIR/"lock.json",lock(paths))
    scores={}
    for m in [3,0,1,2,4,5,6,7]:
        pending=[(e,p,c) for e,p,c in groups(m) if not direct(REPAIR/f"{m}-{e}-{p}.json").exists()]
        if pending:
            with runtime(m) as (call,props),ThreadPoolExecutor(8) as pool:
                session=uuid.uuid4().hex
                template=check(props)
                for e,p,cells in pending:
                    out=list(pool.map(lambda cell:replay(cell,e,call),cells))
                    save(REPAIR/f"{m}-{e}-{p}.json",dict(session=session,template=template,answers=out))
        for e,p,cells in groups(m):
            vals=scores.setdefault(MODELS[m]["label"]+"/"+e,[])
            for cell,items in zip(cells,file(REPAIR/f"{m}-{e}-{p}.json")["answers"],strict=True):
                vals.extend(replay(cell,e,stored=items))
        print(m,[sum(v) for v in scores.values()],flush=True)
    report=dict(scores={k:[sum(v),len(v)] for k,v in scores.items()},
                passed=all(sum(v)>=len(v)*.95 for v in scores.values()),
                hashes={p.name:digest(p) for p in sorted(REPAIR.glob("*.json"))})
    save(ROOT/"reports/pilot5-repair.json",report)
    print(report["passed"])


if __name__=="__main__":
    repair()
