"""Offline, bounded, resumable collection. One immutable JSON record per attempted draw."""
import hashlib
import json
import math
import random
import subprocess
import time
import uuid
from datetime import datetime, timezone
from itertools import product

from mira.plan import ROOT
from mira.storage import atomic_text, direct
from .assets import BASE, MANIFEST, MODELS, ZIP_SHA, digest
from .engine import server, OPTIONS

CONFIG = ROOT / "configs/pilot2.json"
CFG = json.loads(CONFIG.read_text(encoding="utf8"))
DATA = BASE / CFG["id"]
LABELS = [m["label"] for m in MODELS]
PARENTS = [(family, text, i%2) for family, tasks in CFG["tasks"].items()
           for i,text in enumerate(tasks)]
CAPS = CFG["caps"]


def utc():
    return datetime.now(timezone.utc).isoformat()


def cells():
    return product(LABELS, range(len(PARENTS)), "AB", (1,2))


def prompt(p, variant):
    _,text,change = PARENTS[p]
    return text if variant=="A" else text+"\n"+CFG["changes"][change]


def key(cell):
    return "-".join(map(str,cell))


def seed(cell):
    data = str(CFG["seed"])+"/"+key(cell)
    return int(hashlib.sha256(data.encode()).hexdigest()[:8],16) % 2147483647


def put(name, obj):
    path = direct(DATA/name)
    if path.exists():
        if json.loads(path.read_text(encoding="utf8")) != obj:
            raise ValueError("Existing record differs: "+name)
    else:
        atomic_text(path, json.dumps(obj,ensure_ascii=False,sort_keys=True))


def get(name):
    return json.loads(direct(DATA/name).read_text(encoding="utf8"))


def filename(cell, cap):
    return f"{key(cell)}-{cap}.json"


def valid(record, cell, cap):
    if (record["cell"] != list(cell) or record["seed"]!=seed(cell) or record["cap"] != cap or
            record["user"] != prompt(cell[1],cell[2]) or record["system"] != CFG["system"]):
        raise ValueError("Cell identity drift")
    r = record["result"]
    settings = r["generation_settings"]
    for k in ("temperature","top_p","top_k","min_p","repeat_penalty"):
        if not math.isclose(settings[k],CFG["settings"][k],abs_tol=1e-5):
            raise ValueError(f"Sampler drift {k}: {settings[k]}")
    if (settings["seed"] != seed(cell) or settings["n_predict"]!=cap or
            [s.replace("temperature","temp") for s in settings["samplers"]] != ["temp","top_p"]):
        raise ValueError("Seed, cap or sampler mismatch: "+str(settings["samplers"]))
    if r["tokens_evaluated"]<=0 or r["stop_type"] not in ("eos","limit","word"):
        raise ValueError("Unknown inference state")
    return r["stop_type"]=="eos" and not r["truncated"] and bool(r["content"].strip())


def acquire(call, cell):
    user = prompt(cell[1],cell[2])
    messages = [{"role":"system","content":CFG["system"]},{"role":"user","content":user}]
    rendered = None
    first = None
    for cap in CAPS:
        name = filename(cell,cap)
        if direct(DATA/name).exists():
            record = get(name)
        else:
            if rendered is None:
                rendered = call("apply-template", {"messages":messages})["prompt"]
                if user not in rendered or CFG["system"] not in rendered:
                    raise ValueError("Template dropped instructions")
            payload = dict(CFG["settings"], prompt=rendered, seed=seed(cell), n_predict=cap)
            start = time.monotonic()
            response = call("completion", payload)
            result = {k:response[k] for k in ("content","generation_settings","stop_type","truncated",
                                              "tokens_evaluated","tokens_predicted","timings")}
            record = dict(cell=list(cell), seed=seed(cell), cap=cap, session=uuid.uuid4().hex,
                          utc=utc(), latency_ms=round((time.monotonic()-start)*1000), system=CFG["system"],
                          user=user, rendered=rendered, result=result)
            put(name,record)
        ok = valid(record,cell,cap)
        if first is not None and not record["result"]["content"].startswith(first):
            return False
        if ok:
            return True
        first = record["result"]["content"]
    return False


def identity():
    return dict(id=CFG["id"],configs=digest(CONFIG),catalogue=digest(MANIFEST),
                runtime_sha256=ZIP_SHA,options=OPTIONS,authorized_usd=0)


def main():
    direct(DATA).mkdir(exist_ok=True)
    inputs = ["mira/pilot2/collect.py","mira/pilot2/engine.py","mira/pilot2/assets.py",
              "catalogue/pilot2.json","configs/pilot2.json","research/pilot2-protocol.md"]
    if subprocess.call(["git","diff","--quiet","HEAD","--",*inputs],cwd=ROOT):
        raise ValueError("Uncommitted design changes")
    design = identity()
    design["code"] = {p:digest(ROOT/p) for p in inputs}
    if (DATA/"design.json").exists():
        design["commit"] = get("design.json")["commit"]
    else:
        design["commit"] = subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
    put("design.json",design)
    for model in MODELS:
        label=model["label"]
        tasks = [cell for cell in cells() if cell[0]==label]
        random.Random(CFG["seed"]).shuffle(tasks)
        with server(model) as (call, props):
            put(label+".json",dict(source=model, template=props["chat_template"],build=props["build_info"]))
            complete=0
            for i,cell in enumerate(tasks,1):
                complete+=acquire(call,cell)
                if i%32==0:
                    print(label,i,"eligible",complete,flush=True)


if __name__=="__main__":
    main()
