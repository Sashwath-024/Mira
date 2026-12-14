"""Disposable diagnostics on the local smoke run only. No sealed-data input."""
import argparse
import json
import platform
from importlib.metadata import version
import re
import subprocess
import time
from pathlib import Path

import numpy as np
import torch
from safetensors.torch import load_file, save_file
from scipy.sparse import hstack
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from torch import nn

from mira.audit import audited, normalize, report
from mira.storage import atomic_text, direct, staging
from mira.smoke import PLAN, ROOT, SOURCES, sha, utc

CONFIG = ROOT / "configs/diagnostics.json"
C = json.loads(CONFIG.read_text(encoding="utf8"))
LABELS = [s["key"] for s in SOURCES]
GROUPS = list(dict.fromkeys(p["family"] for p in PLAN["parents"]))


def blind(text):
    return re.sub(r"(?i)smollm2?|hugging\s*face(?:tb)?|(?:135|360)\s*m\b", "[redacted]", text)


def vectorizer():
    return TfidfVectorizer(analyzer="char", ngram_range=tuple(C["ngrams"]), lowercase=False)


def pair_features(a, b, interactions):
    columns = [a, b]
    if interactions:
        columns.extend([abs(a-b), a.multiply(b)])
    return hstack(columns, format="csr")


class ByteCNN(nn.Module):
    def __init__(self):
        super().__init__()
        self.lookup = nn.Embedding(257, C["embedding"], padding_idx=0)
        self.convs = nn.ModuleList(nn.Conv1d(C["embedding"], C["filters"], k) for k in C["widths"])
        self.head = nn.Sequential(nn.Dropout(C["dropout"]),
                                  nn.Linear(C["filters"]*len(C["widths"]), len(LABELS)))

    def forward(self, x):
        x = self.lookup(x).transpose(1, 2)
        return self.head(torch.cat([conv(x).relu().amax(-1) for conv in self.convs], dim=1))


def encode(texts):
    x = torch.zeros((len(texts), C["bytes"]), dtype=torch.long)
    for i, text in enumerate(texts):
        data = list(text.encode()[:C["bytes"]])
        x[i, :len(data)] = torch.tensor(data, dtype=torch.long) + 1
    return x


def fit_cnn(x, y, train, val, seed, path, previous=None):
    torch.manual_seed(seed)
    model = ByteCNN()
    if previous is not None:
        if sha(direct(path)) != previous:
            raise ValueError("Checkpoint digest mismatch")
        model.load_state_dict(load_file(str(path)), strict=True)
        model.eval()
        with torch.no_grad():
            return model(x[val]).argmax(1).numpy()
    opt = torch.optim.AdamW(model.parameters(), lr=C["lr"])
    batch = C["batch"]
    for _ in range(C["epochs"]):
        shuffled = train[torch.randperm(len(train))]
        for group in shuffled.split(batch*C["accumulation"]):
            opt.zero_grad()
            for indices in group.split(batch):
                loss = nn.functional.cross_entropy(model(x[indices]), y[indices], reduction="sum")
                (loss/len(group)).backward()
            opt.step()
    model.eval()
    with torch.no_grad():
        prediction = model(x[val]).argmax(1)
    with staging(path) as temp:
        save_file(model.state_dict(), str(temp))
    return prediction.numpy()


def scores(y, pred, overlap):
    keep = ~np.asarray(overlap, dtype=bool)
    return {"n":len(y), "correct":int(np.sum(y == pred)), "accuracy":float(accuracy_score(y, pred)),
            "macro_f1":float(f1_score(y, pred, labels=[0,1], average="macro", zero_division=0)),
            "confusion":confusion_matrix(y, pred, labels=[0,1]).tolist(),
            "no_overlap_n":int(keep.sum()), "no_overlap_correct":int(np.sum(y[keep] == pred[keep]))}


def evaluate(rows, directory, checkpoints, persist):
    torch.set_num_threads(C["threads"])
    torch.use_deterministic_algorithms(True)
    keys = sorted(rows)
    strings = np.array([blind(rows[k]["raw_response"]) for k in keys])
    labels = np.array([LABELS.index(k[0]) for k in keys])
    domains = np.array([GROUPS.index(PLAN["parents"][int(k[1][1:3])]["family"]) for k in keys])
    folds = domains % 3
    lengths = np.array([len(t) for t in strings]).reshape(-1, 1)
    x, y = encode(strings), torch.tensor(labels, dtype=torch.long)
    predictions = {}
    results = {}
    lookup = {k:i for i,k in enumerate(keys)}
    base = np.array([i for i,(_,p,r) in enumerate(keys) if p.endswith("base") and r == 1])
    repeat = np.array([lookup[(keys[i][0],keys[i][1],2)] for i in base])
    changed = np.array([lookup[(keys[i][0],keys[i][1].replace("base","changed"),1)] for i in base])
    normalized = [normalize(t) for t in strings]
    for fold in range(3):
        tr, va = np.flatnonzero(folds != fold), np.flatnonzero(folds == fold)
        known = {normalized[i] for i in tr}

        def record(name, idx, pred, second=None):
            overlap = [normalized[i] in known or (second is not None and normalized[j] in known)
                       for i,j in zip(idx, second if second is not None else idx, strict=True)]
            predictions.setdefault(name, []).extend((int(i),int(p),o) for i,p,o in zip(idx,pred,overlap,strict=True))
            results.setdefault(name, {})[str(fold)] = scores(labels[idx], pred, overlap)

        record("majority", va, np.zeros(len(va), dtype=int))
        length_fit = make_pipeline(StandardScaler(), LogisticRegression(alpha=1/C["C"]))
        record("length", va, length_fit.fit(lengths[tr], labels[tr]).predict(lengths[va]))
        tfidf = vectorizer().fit(strings[tr])
        matrix = tfidf.transform(strings)
        record("char", va, LogisticRegression(alpha=1/C["C"]).fit(matrix[tr], labels[tr]).predict(matrix[va]))
        for seed in C["seeds"]:
            path = directory / f"cnn-{fold}-{seed}.safetensors"
            pred = fit_cnn(x, y, torch.tensor(tr), torch.tensor(va), seed, path, checkpoints.get(path.name))
            checkpoints[path.name] = sha(path)
            persist()
            record(f"cnn-{seed}", va, pred)
        use = folds[base] != fold
        for name, partner in (("repeat",repeat),("ordered",changed),("interactions",changed)):
            # Learn each arm's vocabulary exclusively on the answer pairs it receives.
            vec = vectorizer().fit(strings[np.r_[base[use], partner[use]]])
            design = pair_features(vec.transform(strings[base]),vec.transform(strings[partner]),
                                   name == "interactions")
            fit = LogisticRegression(alpha=1/C["C"]).fit(design[use], labels[base[use]])
            record(name, base[~use], fit.predict(design[~use]), partner[~use])
    for name, items in predictions.items():
        idx, pred, overlap = zip(*items, strict=True)
        if len(set(idx)) != len(idx):
            raise ValueError("duplicate out-of-fold prediction")
        results[name]["pooled"] = scores(labels[list(idx)], np.array(pred), overlap)
    atomic_text(directory/"predictions.json", json.dumps(predictions))
    return dict(metrics=results, prediction_sha256=sha(directory/"predictions.json"),
                cnn_clipped=sum(len(t.encode()) > C["bytes"] for t in strings),
                redacted=sum(t != rows[k]["raw_response"] for t,k in zip(strings,keys,strict=True)))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--resume", help="Name of an interrupted local diagnostics run")
    args = parser.parse_args()
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True, cwd=ROOT).strip()
    rows = audited()
    audit = report(rows)
    if args.resume and not re.fullmatch(r"diagnostics-[0-9]+", args.resume):
        parser.error("Invalid run name")
    directory = ROOT / "runs" / (args.resume or f"diagnostics-{time.time_ns()}")
    if directory.resolve() != directory:
        raise ValueError("Refusing redirected run directory")
    identity = dict(revision=revision, audit=audit, config_sha256=sha(CONFIG),
                    runtime=[platform.python_version(),*(version(p) for p in
                             ("torch","numpy","scikit-learn","scipy","safetensors"))],
                    lock_sha256=sha(ROOT/"requirements-win-cpu.txt"),
                    script_sha256=sha(Path(__file__)), labels=LABELS, groups=GROUPS)
    manifest = direct(directory/"run.json")
    if args.resume:
        state = json.loads(manifest.read_text(encoding="utf8"))
        for child in directory.iterdir():
            direct(child)
            if child.name not in {"run.json","predictions.json",*state["weights"]}:
                raise ValueError("Untracked resume artifact")
        if state["status"] == "completed" or any(state[k] != v for k,v in identity.items()):
            raise ValueError("Incompatible or completed run")
        state.setdefault("restarts", []).append([utc(),state.pop("error", "interrupted")])
        state["status"] = "running"
    else:
        directory.mkdir(parents=True)
        state = dict(identity, started=utc(), weights={}, status="running")

    def persist():
        atomic_text(manifest, json.dumps(state, indent=2))

    persist()
    try:
        state.update(evaluate(rows, directory, state["weights"], persist))
        state["status"] = "completed"
    except Exception as exc:
        state.update(status="failed", error=type(exc).__name__)
        raise
    finally:
        state["ended"] = utc()
        persist()
    print(directory)
    for name, values in state["metrics"].items():
        print(name, values["pooled"])


if __name__ == "__main__":
    main()
