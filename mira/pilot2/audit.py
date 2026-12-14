"""Rebuild the frozen grid from source metadata; never pass measurement metadata to models."""
import hashlib
import json
import re
import unicodedata
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from statistics import mean

from mira.plan import ROOT
from mira.storage import direct
from .assets import BASE, MODELS, check, digest
from .collect import (CAPS, CFG, DATA, LABELS, PARENTS, cells, filename, get,
                      identity, prompt, valid)

REDACT = re.compile(r"(?i)<\|[^<>\n]{1,50}\|>|\b(?:smollm2?|qwen(?:2[.]5)?|liquid(?:ai)?|lfm2?|hugging\s*face(?:tb)?|alibaba|350m|360m|700m|0[.]5b)\b")


def clean(text):
    return REDACT.sub("[redacted]", text)


def normalized(text):
    return " ".join(unicodedata.normalize("NFKC",text).lower().split()).encode("ascii","replace").decode()


def groups(p):
    return PARENTS[p][0]


def require(value, message):
    if not value:
        raise ValueError(message)


def snapshot():
    design = get("design.json")
    require(all(design.get(k)==v for k,v in identity().items()),"design drift")
    require(all(digest(ROOT/p)==v for p,v in design["code"].items()),"collector version drift")
    expected = {"design.json"}
    templates = {}
    for source in MODELS:
        label=source["label"]
        expected.add(label+".json")
        meta = get(label+".json")
        require(meta["source"]==source and meta["build"]=="b13171-88405c1af","identity mismatch")
        check(BASE/source["file"],source["sha256"])
        templates[label]=hashlib.sha256(meta["template"].encode()).hexdigest()
    sessions, seeds = set(), set()
    frames=defaultdict(set)
    replies, invalid, stable = {}, {}, []
    stats={s:Counter() for s in LABELS}
    for cell in cells():
        source,p,variant,rep=cell
        counts=stats[source]
        first=None
        for cap in CAPS:
            name=filename(cell,cap)
            expected.add(name)
            r=get(name)
            ok=valid(r,cell,cap)
            require(r["session"] not in sessions and r["latency_ms"]>=0 and r["utc"],"session drift")
            sessions.add(r["session"])
            user=prompt(p,variant)
            require(user in r["rendered"] and CFG["system"] in r["rendered"],"template issue")
            frames[p,variant].add(r["rendered"])
            out=r["result"]
            require(out["tokens_predicted"]>=0,"negative token count")
            counts["attempts"]+=1
            counts["all_generated_tokens"]+=out["tokens_predicted"]
            counts["all_prompt_tokens"]+=out["tokens_evaluated"]
            counts["ms"]+=r["latency_ms"]
            counts[f"{cap}_{out['stop_type']}"]+=1
            stable.append([cell,cap,r["seed"],r["rendered"],out["content"],out["stop_type"],
                           out["tokens_evaluated"],out["tokens_predicted"],out["truncated"]])
            if first is None:
                require(r["seed"] not in seeds,"non-independent seed")
                seeds.add(r["seed"])
                first=out["content"]
            elif not out["content"].startswith(first):
                invalid[cell]="prefix mismatch"
                break
            if ok:
                replies[cell]=out
                counts["eligible"]+=1
                counts["recovered"]+=int(cap!=CAPS[0])
                break
        if cell not in replies:
            invalid.setdefault(cell, "empty, context overflow or non-EOS")
    actual={path.name for path in DATA.iterdir()}
    require(expected==actual,"missing or extra records")
    require(all(len(renderings)==1 for renderings in frames.values()),"visible templates differ")
    complete=set(range(len(PARENTS)))-{k[1] for k in invalid}
    strict=complete-{k[1] for k,v in replies.items() if len(normalized(clean(v["content"])))<CFG["width"]}
    raw={k:clean(v["content"]) for k,v in replies.items() if k[1] in complete}
    flags=[]
    for i in range(len(PARENTS)):
        for j in range(i):
            if max(SequenceMatcher(None,normalized(prompt(i,v)),normalized(prompt(j,v))).ratio()
                   for v in "AB")>=.85:
                flags.append([i,j])
    signatures=defaultdict(set)
    for k,t in raw.items():
        signatures[normalized(t)].add(k[0])
    families=set(CFG["tasks"])
    by_model={}
    for s in LABELS:
        texts=[v for k,v in raw.items() if k[0]==s]
        repeats=[normalized(v)==normalized(raw[s,p,b,2]) for (m,p,b,r),v in raw.items() if m==s and r==1]
        by_model[s]=dict(stats[s],mean_chars=mean(map(len,texts)) if texts else None,
                         identical_repeats=sum(repeats),repeat_comparisons=len(repeats),
                         cnn_clipped=sum(len(t.encode())>CFG["cnn"]["limit"] for t in texts))
    files={n:digest(direct(DATA/n)) for n in sorted(expected)}
    summary=dict(id=CFG["id"],commit=design["commit"],templates=templates,models=by_model,
                 cells=len(seeds),attempts=len(sessions),invalid={str(k):v for k,v in invalid.items()},
                 complete=sorted(complete),strict=sorted(strict),near_prompt_pairs=flags,
                 dropped_strict=sorted(complete-strict),
                 shared_normalized=sum(len(a)>1 for a in signatures.values()),
                 normalized_duplicates=len(raw)-len(signatures),
                 redactions=sum(v["content"]!=clean(v["content"]) for v in replies.values()),
                 grid_gate=len(complete)>=.95*len(PARENTS) and set(map(groups,complete))==families,
                 strict_gate=len(strict)>=16 and set(map(groups,strict))==families,
                 content_sha256=hashlib.sha256(json.dumps(stable).encode()).hexdigest(),
                 record_sha256=hashlib.sha256(json.dumps(files,sort_keys=True).encode()).hexdigest())
    return summary,raw,replies,files


if __name__=="__main__":
    print(json.dumps(snapshot()[0], indent=2))
