"""Offline, hash-checked, resumable pilot. Files remain private under data/."""
import hashlib
import json
import random
import subprocess
import time
import uuid
from itertools import product
from pathlib import Path
from mira.plan import ROOT
from mira.storage import atomic_text, direct
from mira.pilot2.assets import MODELS, MANIFEST, ZIP_SHA, digest, check, BASE
from mira.pilot2.engine import server, OPTIONS
from mira.pilot2.collect import utc
from .tasks import GRID, C, CONFIG, KINDS

DATA=ROOT/"data"/C["id"]
LABELS=[s["label"] for s in MODELS]
INPUTS=[CONFIG,MANIFEST,Path(__file__),Path(__file__).with_name("tasks.py"),
        ROOT/"research/pilot3-protocol.md",ROOT/"mira/pilot2/engine.py",ROOT/"mira/pilot2/assets.py"]


def cells():
    return product(range(len(LABELS)),range(len(GRID)),range(len(KINDS)),range(2))


def seed(cell):
    return int(hashlib.sha256(str([C["seed"],*cell]).encode()).hexdigest()[:8],16)%2147483647


def tag(cell):
    return "-".join(map(str,cell))


def path(cell,cap):
    return direct(DATA/f"{tag(cell)}-{cap}.json")


def store(file,row):
    if direct(file).exists():
        if json.loads(file.read_text(encoding="utf8"))!=row:
            raise ValueError("Refusing to overwrite "+file.name)
    else:
        atomic_text(file,json.dumps(row,ensure_ascii=False,sort_keys=True))


def lock():
    return dict(id=C["id"],hashes={p.relative_to(ROOT).as_posix():digest(p) for p in INPUTS},
                options=OPTIONS,archive=ZIP_SHA,spend=0)


def messages(task,arm,history=None):
    conversation=[{"role":"system","content":C["system"]}]
    if task["kind"]=="review" and arm:
        if history is None:
            raise ValueError("Missing prior answer")
        conversation.extend([{"role":"user","content":task["prompts"][0]},
                             {"role":"assistant","content":history}])
    return conversation+[{"role":"user","content":task["prompts"][arm]}]


def validate(r,cell,cap,chat):
    if (r["messages"]!=chat or r["cell"]!=list(cell) or r["seed"]!=seed(cell)
        or r["cap"]!=cap or r["input"]<=0 or r["output"]<0
        or r["stop"] not in ("eos","limit","word") or r["ms"]<0):
        raise ValueError("Invalid evidence "+tag(cell))
    if not all(turn["content"] in r["rendered"] for turn in chat):
        raise ValueError("Template omitted content")
    settings=r["settings"]
    for k in ("temperature","top_p","top_k","min_p","repeat_penalty"):
        if abs(settings[k]-C["settings"][k])>1e-5:
            raise ValueError("Sampler mismatch")
    if (settings["seed"]!=seed(cell) or settings["n_predict"]!=cap or
            [s.replace("temperature","temp") for s in settings["samplers"]]!=["temp","top_p"]):
        raise ValueError("Sampling drift")
    return r["stop"]=="eos" and not r["overflow"] and bool(r["text"].strip())


def draw(cell,history,call=None):
    _,p,k,v=cell
    chat=messages(GRID[p][k],v,history)
    rows=[]
    valid=False
    for cap in C["caps"]:
        file=path(cell,cap)
        if not file.exists() and call:
            rendered=call("apply-template",{"messages":chat})["prompt"]
            params=dict(C["settings"],prompt=rendered,seed=seed(cell),n_predict=cap)
            start=time.monotonic()
            out=call("completion",params)
            r=dict(messages=chat,cell=list(cell),seed=seed(cell),cap=cap,session=uuid.uuid4().hex,
                   timestamp=utc(),ms=round(1000*(time.monotonic()-start)),rendered=rendered,
                   input=out["tokens_evaluated"],output=out["tokens_predicted"],
                   settings=out["generation_settings"],stop=out["stop_type"],overflow=out["truncated"],
                   text=out["content"])
            store(file,r)
        r=json.loads(file.read_text(encoding="utf8"))
        rows.append(r)
        valid=validate(r,cell,cap,chat)
        if valid:
            valid=r["text"].startswith(rows[0]["text"])
            break
    return rows,valid


def main():
    direct(DATA).mkdir(exist_ok=True)
    if subprocess.call(["git","diff","--quiet","HEAD","--",*map(str,INPUTS)],cwd=ROOT):
        raise ValueError("Commit collection design first")
    store(DATA/"lock.json",lock())
    store(DATA/"prompts.json",GRID)
    order=list(product(range(len(GRID)),range(len(KINDS))))
    random.Random(C["seed"]).shuffle(order)
    for m,model in enumerate(MODELS):
        with server(model) as (call,props):
            store(DATA/f"source-{m}.json",dict(source=model,template=props["chat_template"],
                                               build=props["build_info"]))
            complete=0
            for i,(p,k) in enumerate(order,1):
                history=None
                for v in (0,1):
                    rows,ok=draw((m,p,k,v),history,call)
                    complete+=int(ok)
                    # Never insert a censored answer into a correction turn.
                    history=rows[-1]["text"] if ok else "[No completed answer]"
                if i%20==0:
                    print(model["label"],2*i,complete,flush=True)


if __name__=="__main__":
    main()
