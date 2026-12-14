"""Offline collection. Four environments, two matched independent native draws."""
import argparse
import hashlib
import json
import random
import subprocess
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
from pathlib import Path
from mira.pilot2.assets import ZIP_SHA
from mira.storage import atomic_text,direct
from .assets import CAT,MODELS,location,digest
from .engine import server,OPTIONS
from .tasks import C,CONFIG,ROOT,GRID,KIND

DATA=ROOT/"data"/C["id"]
INPUTS=[CONFIG,CAT,ROOT/"research/pilot4-protocol.md",*(Path(__file__).with_name(n+".py")
        for n in ("tasks","assets","engine","collect"))]


def design():
    return {"hashes":{f.relative_to(ROOT).as_posix():digest(f) for f in INPUTS},
            "runtime":ZIP_SHA,"options":OPTIONS,"cost":0}


def put(name,record):
    path=direct(DATA/name)
    if path.exists():
        if json.loads(path.read_text(encoding="utf8"))!=record:
            raise ValueError("incompatible record "+name)
    else:
        atomic_text(path,json.dumps(record,ensure_ascii=False,sort_keys=True))


def seed(m,p,k,r,v):
    return int(hashlib.sha256(str((C["seed"],m,p,k,r,v)).encode()).hexdigest()[:8],16)%2147483647


def panels(env):
    return (0,) if env=="cpu" else (0,4,8,12) if env=="plain" else range(16)


def prompts(p,k,v,env,history):
    q=GRID[p][k]
    chat=[dict(role="system",content=C["shift" if env=="shift" else "system"])]
    if q["kind"]=="review" and v:
        chat.extend([dict(role="user",content=q["prompts"][0]),dict(role="assistant",content=history)])
    chat.append(dict(role="user",content=q["prompts"][v]))
    return chat


def validate(row):
    m,p,k,r,v=row["id"]
    cfg=row["settings"]
    if cfg["seed"]!=seed(m,p,k,r,v) or cfg["n_predict"]!=row["cap"]:
        raise ValueError("seed/cap drift")
    for name in ("temperature","top_p","top_k","min_p","repeat_penalty"):
        if abs(cfg[name]-C["settings"][name])>1e-5:
            raise ValueError("sampler mismatch")
    if [s.replace("temperature","temp") for s in cfg["samplers"]]!=["temp","top_p"]:
        raise ValueError("sampler ordering")
    return row["stop"]=="eos" and not row["overflow"] and bool(row["text"].strip())


def query(call,m,p,k,r,env):
    answers=[]
    history=None
    for v in range(2 if env=="native" else 1):
        chat=prompts(p,k,v,env,history)
        if env=="plain":
            rendered="System: "+chat[0]["content"]+"\nUser: "+chat[1]["content"]+"\nAssistant:"
        else:
            rendered=call("apply-template",dict(messages=chat))["prompt"]
        if not all(x["content"] in rendered for x in chat):
            raise ValueError("missing prompt")
        attempts=[]
        for cap in C["caps"]:
            settings=dict(C["settings"],prompt=rendered,seed=seed(m,p,k,r,v),n_predict=cap)
            start=time.monotonic()
            res=call("completion",settings)
            row=dict(id=[m,p,k,r,v],env=env,rendered=rendered,chat=chat,cap=cap,session=uuid.uuid4().hex,
                     utc=datetime.now(timezone.utc).isoformat(),ms=round(1000*(time.monotonic()-start)),
                     settings=res["generation_settings"],text=res["content"],stop=res["stop_type"],
                     overflow=res["truncated"],input=res["tokens_evaluated"],output=res["tokens_predicted"])
            attempts.append(row)
            if validate(row):
                break
        usable=validate(row) and row["text"].startswith(attempts[0]["text"])
        history=row["text"] if usable else "[No completed answer]"
        answers.append(attempts)
    return answers


def collect(m,cpu):
    src=MODELS[m]
    envs=["cpu"] if cpu else ["native","shift","plain"]
    pending=[(e,p) for e in envs for p in panels(e) if not direct(DATA/f"{m}-{e}-{p}.json").exists()]
    if not pending:
        return
    random.Random(C["seed"]).shuffle(pending)
    with server(src,location(m),cpu=cpu) as (call,props), ThreadPoolExecutor(C["slots"]) as pool:
        put(f"source-{m}.json",dict(source=src,template=props["chat_template"],build=props["build_info"]))
        for i,(env,p) in enumerate(pending,1):
            jobs=[pool.submit(query,call,m,p,k,r,env) for r in range(2 if env=="native" else 1)
                  for k in range(8)]
            records=[result for job in jobs for result in job.result()]
            put(f"{m}-{env}-{p}.json",records)
            if i%8==0 or i==len(pending):
                print(src["label"],env,i,len(pending),flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("models",nargs="*",type=int,choices=range(8))
    parser.add_argument("--cpu",action="store_true")
    args=parser.parse_args()
    if subprocess.call(["git","diff","--quiet","HEAD","--",*map(str,INPUTS)],cwd=ROOT):
        raise ValueError("uncommitted lock inputs")
    direct(DATA).mkdir(exist_ok=True)
    put("design.json",design())
    put("tasks.json",GRID)
    for idx in args.models or range(8):
        collect(idx,args.cpu)
