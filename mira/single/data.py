"""Deterministic paired splits and response-only masking."""
import hashlib,re,json
from collections import Counter
import numpy as np
from .acquire import BASE,ROOT,digest,file,save,ensure,direct,SOURCES

LABELS=["gpt-4o-mini_2024-07-18","gpt-5-nano-2025-08-07","claude-3-5-haiku-20241022","claude-sonnet-4-5-20250929",
        "Qwen_Qwen3-30B-A3B-Instruct-2507-FP8","grok-4-1-fast-reasoning"]
NEW=("xsum","narrative_qa","math")
SEED=130719
MASK=re.compile(r"\b(?:openai|anthropic|claude|chatgpt|gpt|gemini|google|deepmind|gemma|qwen|xai|grok|haiku|sonnet|opus|alibaba|deepseek|kimi|llama|mistral)(?:[-_. ]?\d+[a-z]?)?(?:[-_.]\d+)*\b",re.I)
BAD=re.compile(r"<\||\|>|</?(?:analysis|reasoning|think)>",re.I)


def clean(t):
    ensure(isinstance(t,str) and len(t)<=32768,"schema")
    return MASK.sub("[masked]",t) if t.strip() and not BAD.search(t) else ""


def norm(t):
    return " ".join(t.casefold().split())


def dataset():
    texts=[]
    keys=[]
    labels=[]
    splits=[]
    counts={}
    domains=[]
    hashes={}
    for line in SOURCES:
        name,_,h=line.split()
        p=BASE/(name+".json")
        obj=file(p)
        ensure(obj["source"]==h,"pin")
        hashes[name]=digest(p)
        if name=="wiki_fact":
            continue
        a=obj["records"]
        ids=set.intersection(*(set(a[k]) for k in LABELS))
        ensure(all(set(a[k])==ids for k in LABELS),"incomplete grid")
        c=counts[name]=Counter()
        order=sorted(ids,key=lambda i:hashlib.sha256(f"{SEED}/{name}/{i}".encode()).digest())
        for j,i in enumerate(order):
            role="novel" if name in NEW else ("fit" if j<int(len(ids)*.65) else "dev" if j<int(len(ids)*.75) else "cal" if j<int(len(ids)*.85) else "test")
            row=[clean(a[k][i]) for k in LABELS]
            c.update(items=1,invalid=row.count(""),masked=sum("[masked]" in t for t in row),
                     identical_known=int(len(set(map(norm,row[:4])))==1),ties=int(len(set(map(norm,row[:4])))<4))
            for m,t in enumerate(row):
                if m>=4 and role in ("fit","dev","cal"):
                    continue
                texts.append(t)
                keys.append(name+"/"+i)
                domains.append(name)
                labels.append(m)
                splits.append(role)
    x,y,s,k,d=map(np.array,(texts,labels,splits,keys,domains))
    ensure(len(set(zip(k,y)))==len(k) and len(set(zip(k,s)))==len(set(k)),"leakage")
    ensure((y[s=="fit"]<4).all(),"unseen leakage")
    receipt=dict(sources=hashes,counts=counts,splits=dict(Counter(s.tolist())),labels=LABELS,
                 manifest=hashlib.sha256(json.dumps(list(zip(keys,labels,splits))).encode()).hexdigest())
    target=ROOT/"reports/single-data.json"
    if target.exists():
        ensure(file(target)==receipt,"paired source or split changed")
    else:
        save(target,receipt)
    return x,y,s,k,d


if __name__=="__main__":
    print([v.shape for v in dataset()])
