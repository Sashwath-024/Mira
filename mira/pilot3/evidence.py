"""Integrity check and evidence matrix. All metadata remain outside predictor inputs."""
import json
from collections import Counter,defaultdict
from hashlib import sha256
from mira.pilot2.audit import clean,normalized
from .collect import (LABELS,DATA,GRID,KINDS,MODELS,BASE,C,draw,seed,lock,
                      check,direct,digest,path)
from .verify import grade,transitions,TRANSITIONS,FLAGS,STRUCT


def require(ok,why):
    if not ok:
        raise ValueError(why)


def read():
    seen=set()
    frames=defaultdict(set)
    files={}
    def load(name):
        f=direct(DATA/name)
        files[name]=digest(f)
        return json.loads(f.read_text(encoding="utf8"))
    require(load("lock.json")==lock() and load("prompts.json")==GRID,"lock drift")
    rows={}
    counts=defaultdict(Counter)
    outcomes=defaultdict(Counter)
    prompts=defaultdict(set)
    repeats=defaultdict(set)
    for m,source in enumerate(MODELS):
        info=load(f"source-{m}.json")
        check(BASE/source["file"],source["sha256"])
        require(info["source"]==source and info["template"] and info["build"]=="b13171-88405c1af","model drift")
        for p,panel in enumerate(GRID):
            for k,task in enumerate(panel):
                history=None
                kind=KINDS[k]
                stats=counts[LABELS[m]]
                answers=[]
                for v in (0,1):
                    key=(m,p,k,v)
                    attempts,ok=draw(key,history)
                    for a in attempts:
                        f=path(key,a["cap"])
                        files[f.name]=digest(f)
                        require(a["session"] not in seen,"duplicate session")
                        seen.add(a["session"])
                        stats["attempts"]+=1
                        stats["tokens"]+=a["input"]+a["output"]
                        stats["generated"]+=a["output"]
                        stats[str(a["cap"])+"_"+a["stop"]]+=1
                    r=attempts[-1]
                    if v==0 or kind!="review":
                        frames[p,k,v].add(r["rendered"])
                    else:
                        require(r["messages"][2]["content"]==history,"review history drift")
                    prompts[tuple(x["content"] for x in r["messages"] if x["role"]=="user")].add(p)
                    history=r["text"] if ok else "[No completed answer]"
                    text=clean(r["text"]) if ok else ""
                    if text:
                        repeats[normalized(text)].add(p)
                    g=grade(task,v,text)
                    stats["valid_calls"]+=int(ok)
                    stats["redacted"]+=int(ok and text!=r["text"])
                    rows[key]=(text,g,ok,sum(x["input"]+x["output"] for x in attempts),
                               len(attempts),sum(x["output"] for x in attempts))
                    answers.append((g,ok))
                a,b=[x[0] for x in answers]
                if all(x[1] for x in answers):
                    for group in (kind,kind+"/"+LABELS[m]):
                        tally=outcomes[group]
                        tally["pairs"]+=1
                        for role,g in zip("AB",(a,b)):
                            tally.update({role+"_"+f:x for f,x in zip(FLAGS,g.flags)})
                            if kind=="code":
                                tally.update({role+"_"+f:x for f,x in zip(STRUCT,g.shape)})
                        tally.update(dict(zip(TRANSITIONS,transitions(a,b))))
                        tally["both_parsed"]+=int(a.answer is not None and b.answer is not None)
                else:
                    stats["incomplete_pairs"]+=1
    require(set(files)=={f.name for f in DATA.iterdir()},"unexpected files")
    require(all(len(x)==1 for x in frames.values()),"rendering mismatch")
    require(all(len(x)==1 for x in prompts.values()),"duplicate task history across panels")
    require(len(set(map(seed,rows)))==len(rows)==800,"grid or seed mismatch")
    summary=dict(sources=dict(counts),outcomes=dict(outcomes),attempts=len(seen),cells=len(rows),
                 shared_normalized_strings=sum(len(v)>1 for v in repeats.values()),
                 complete_pairs=sum(outcomes[k]["pairs"] for k in KINDS),
                 gate=all(s["valid_calls"]>=152 for s in counts.values()) and
                      all(outcomes[k]["pairs"]>=45 for k in KINDS),
                 digest=sha256(json.dumps(files,sort_keys=True).encode()).hexdigest())
    return rows,summary,files


if __name__=="__main__":
    _,s,_=read()
    print(s["gate"],s["complete_pairs"],s["sources"])
