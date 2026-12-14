"""Local, fixed-grid smoke collection. No network, tools, uploads or model-supplied code."""
import argparse
import gc
import hashlib
import json
import os
import platform
import random
import sqlite3
import subprocess
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

from mira.plan import ROOT
from mira.storage import direct

CONFIG = ROOT / "configs/smoke.json"
CATALOGUE = ROOT / "catalogue/local.json"
DB = ROOT / "data/smoke-v1.sqlite"
PLAN = json.loads(CONFIG.read_text(encoding="utf8"))
SOURCES = json.loads(CATALOGUE.read_text(encoding="utf8"))
RUN = PLAN["id"]


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def utc():
    return datetime.now(timezone.utc).isoformat()


def artifact(source):
    directory = direct(ROOT / "data/weights" / source["key"])
    if directory.is_symlink() or set(p.name for p in directory.iterdir()) != set(source["sha256"]):
        raise ValueError("Unexpected artifact layout")
    for name, digest in source["sha256"].items():
        path = direct(directory / name)
        if path.is_symlink() or sha(path) != digest:
            raise ValueError(f"Artifact mismatch: {name}")
    return directory


def prompts():
    for i, parent in enumerate(PLAN["parents"]):
        for j, variant in enumerate(("base", "changed")):
            yield f"p{i:02}-{variant}", parent["family"], f"p{i:02}", variant, parent[variant], parent["expected"][j]


def seed_for(key, pid, rep):
    token = f"{PLAN['seed']}/{key}/{pid}/{rep}"
    return int(hashlib.sha256(token.encode()).hexdigest()[:8], 16)


def grid():
    return {(s["key"], p[0], rep) for s in SOURCES for p in prompts() for rep in (1, 2)}


def setup(db, revision):
    db.execute("PRAGMA foreign_keys=ON")
    if not db.execute("SELECT 1 FROM sqlite_master WHERE name='run'").fetchone():
        db.executescript((ROOT / "mira/schema.sql").read_text(encoding="utf8"))
        db.executescript("""
            CREATE TRIGGER smoke_only BEFORE INSERT ON run WHEN NEW.kind != 'smoke'
            BEGIN SELECT RAISE(ABORT, 'smoke-only database'); END;
            CREATE TRIGGER immutable_run BEFORE UPDATE ON run
            BEGIN SELECT RAISE(ABORT, 'immutable smoke run'); END;
        """)
        with db:
            db.execute("INSERT INTO run VALUES(?,?,?,?,?,?,?)",
                       (RUN, RUN, revision, sha(CONFIG), sha(CATALOGUE), utc(), "smoke"))
            for s in SOURCES:
                if s["purpose"] != "local-smoke-only" or s["license"] != "Apache-2.0":
                    raise ValueError("Unreviewed source")
                db.execute("INSERT INTO source VALUES(?,?,?,?,?,?,?,?,?,?)",
                           (s["key"], s["family"], s["model_id"], s["revision"], None, "local",
                            s["sha256"]["model.safetensors"], "research/access.md", "research", 0))
            for pid, family, parent, variant, body, expected in prompts():
                if variant == "base":
                    db.execute("INSERT INTO template VALUES(?,?,?)", (parent, family, "smoke"))
                    db.execute("INSERT INTO parent VALUES(?,?)", (parent, parent))
                db.execute("INSERT INTO prompt VALUES(?,?,?,?,?)",
                           (pid, parent, variant, body, json.dumps(expected)))
    record = db.execute("SELECT run_id,git_revision,config_sha256,catalogue_sha256,kind FROM run").fetchall()
    if record != [(RUN, revision, sha(CONFIG), sha(CATALOGUE), "smoke")]:
        raise ValueError("Resume requires the original run and manifests")


def generate(db, source):
    import torch
    import transformers
    from transformers import AutoModelForCausalLM, AutoTokenizer

    key = source["key"]
    done = set(db.execute("SELECT source_id,prompt_id,repetition FROM response"))
    pending = sorted(t for t in grid() - done if t[0] == key)
    if not pending:
        return
    random.Random(PLAN["seed"]).shuffle(pending)
    directory = artifact(source)
    torch.set_num_threads(PLAN["threads"])
    torch.use_deterministic_algorithms(True)
    tokenizer = AutoTokenizer.from_pretrained(directory, local_files_only=True, trust_remote_code=False)
    model = AutoModelForCausalLM.from_pretrained(
        directory, local_files_only=True, use_safetensors=True, trust_remote_code=False,
        dtype=torch.float32, attn_implementation="eager").eval()
    bodies = {p[0]: p[4] for p in prompts()}
    for index, (_, pid, rep) in enumerate(pending, 1):
        seed = seed_for(key, pid, rep)
        torch.manual_seed(seed)
        messages = [{"role": "system", "content": PLAN["system"]}, {"role": "user", "content": bodies[pid]}]
        text = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        ids = tokenizer(text, add_special_tokens=False, return_tensors="pt")["input_ids"]
        start = time.perf_counter()
        with torch.inference_mode():
            output = model.generate(input_ids=ids, attention_mask=torch.ones_like(ids),
                                    pad_token_id=tokenizer.eos_token_id, **PLAN["settings"])
        elapsed = round(1000 * (time.perf_counter() - start))
        tokens = output[0, ids.shape[1]:]
        raw = tokenizer.decode(tokens, skip_special_tokens=True)
        issue = None if tokens[-1].item() == tokenizer.eos_token_id else "length"
        if not raw.strip():
            issue = "empty"
        settings = dict(PLAN["settings"], seed=seed, torch=str(torch.__version__),
                        transformers=transformers.__version__, python=platform.python_version(),
                        dtype="float32", device="cpu", threads=PLAN["threads"], attention="eager")
        with db:
            db.execute("INSERT INTO response VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                       (uuid.uuid4().hex, RUN, pid, key, "E0", rep, uuid.uuid4().hex, utc(),
                        json.dumps(settings, sort_keys=True), raw, "text", None, issue,
                        ids.shape[1], len(tokens), elapsed, 0))
        if index % 8 == 0:
            print(key, index, "of", len(pending), flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", choices=[s["key"] for s in SOURCES])
    args = parser.parse_args()
    os.environ.update(HF_HUB_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1",
                      TOKENIZERS_PARALLELISM="false", HF_HUB_DISABLE_PROGRESS_BARS="1")
    direct(DB).parent.mkdir(exist_ok=True)
    for suffix in ("-journal","-wal","-shm"):
        direct(str(DB)+suffix)
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    if subprocess.call(["git", "diff", "--quiet", "HEAD", "--", "mira/smoke.py", "mira/schema.sql",
                        "catalogue/local.json", "configs/smoke.json"], cwd=ROOT):
        raise RuntimeError("Commit collection inputs first")
    db = sqlite3.connect(DB)
    try:
        setup(db, revision)
        for source in SOURCES:
            if args.only in (None, source["key"]):
                generate(db, source)
                gc.collect()
    finally:
        db.close()


if __name__ == "__main__":
    main()
