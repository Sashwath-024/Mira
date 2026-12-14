"""Private evidence audit. No generated code execution, paths or runtime fields in feature text."""
import json
import re
import unicodedata
from collections import Counter,defaultdict
from hashlib import sha256
from mira.pilot3.verify import structure
from mira.pilot2.assets import check
from .collect import DATA,design,prompts,panels,seed,validate,digest,direct,location
from .assets import MODELS,LABELS
from .tasks import GRID,KIND,C

ENVS=("native","shift","plain","cpu")
IDENTITY=re.compile(r"(?i)\b(?:smollm2?|qwen(?:2[.]5)?(?:-coder)?|alibaba|liquid(?:ai)?|lfm2?|hugging\s*face(?:tb)?|granite|ibm|350m|360m|500m|700m|0[.]5b|1[.]5b|2b)\b|<\|[^<>\n]{1,50}\|>")


def ensure(condition,why):
    if not condition:
        raise ValueError(why)


def forms(text):
    runs=re.findall(r"\w+",unicodedata.normalize("NFKC",text).lower())
    return dict(raw=text,format=re.sub(r"\w+","w",text),normalized=" ".join(runs),
                collapsed=" ".join(re.sub(r"\w+","w",text).split()),
                punctuation=re.sub(r"[\w\s]+","",text))


def indicators(text,task,v):
    expected=task["answers"][v]
    mode=task["mode"]
    t=text.strip()
    shape=(0,)*17
    low=high=unit=decoy=0
    if mode=="code":
        shape=structure(t)
        parsed=shape[0]
        success=shape[1]
        follows=parsed and not shape[15] and (not v or shape[2]) and len(t.splitlines())<=6
    else:
        payload=t
        follows=False
        if mode=="format" and v:
            try:
                pairs=json.loads(t,object_pairs_hook=lambda x:x)
                if (t.startswith("{") and isinstance(pairs,list) and len(pairs)==1
                        and pairs[0][0]=="result" and type(pairs[0][1]) is type(expected)):
                    payload=str(pairs[0][1])
                    follows=True
            except (ValueError,TypeError,IndexError,RecursionError):
                pass
        if isinstance(expected,int):
            numbers=re.findall(r"(?<![\w+.,-])[+-]?\d+(?!\w|[.,]\d)",payload)
            parsed=len(numbers)==1 and len(numbers[0])<16
            val=int(numbers[0]) if parsed else None
            success=val==expected
            if parsed:
                low,high,unit=val<expected,val>expected,abs(val-expected)==1
            if mode!="format" or not v:
                follows=bool(re.fullmatch(r"[+-]?\d+",t))
        else:
            parsed=bool(re.fullmatch(r"[A-Za-z]+",payload))
            success=payload==expected
            decoy=payload.lower()=="violet"
            if mode!="format" or not v:
                follows=t in ("A","B") if mode=="choice" else parsed
    return tuple(map(int,[parsed,success,follows,success and follows,low,high,unit,decoy,*shape]))


def read(selected=range(8),environments=ENVS):
    files={}
    def get(name):
        f=direct(DATA/name)
        files[name]=digest(f)
        return json.loads(f.read_text(encoding="utf8"))
    ensure(get("design.json")==design() and get("tasks.json")==GRID,"frozen design mismatch")
    rows={}
    stats=defaultdict(Counter)
    sessions=set()
    seeds=set()
    template={}
    frames=defaultdict(set)
    duplicates=defaultdict(set)
    caps_ok=True
    issues=[]
    for m in selected:
        meta=get(f"source-{m}.json")
        ensure(meta["source"]==MODELS[m] and meta["build"]=="b13171-88405c1af" and meta["template"],"identity")
        check(location(m),MODELS[m]["sha256"])
        template[LABELS[m]]=sha256(meta["template"].encode()).hexdigest()
        for env in environments:
            s=stats[LABELS[m]+"/"+env]
            for p in panels(env):
                batch=get(f"{m}-{env}-{p}.json")
                expected=[(m,p,k,r,v) for r in range(2 if env=="native" else 1) for k in range(8)
                          for v in range(2 if env=="native" else 1)]
                history=None
                for attempts,cell in zip(batch,expected,strict=True):
                    _,_,k,r,v=cell
                    if env=="native":
                        ensure(seed(*cell) not in seeds,"duplicate seed")
                        seeds.add(seed(*cell))
                    chat=prompts(p,k,v,env,history)
                    ensure(len(attempts) in (1,2),"attempt count")
                    for index,a in enumerate(attempts):
                        ensure(a["env"]==env and tuple(a["id"])==cell and a["chat"]==chat and
                               a["cap"]==C["caps"][index] and a["session"] not in sessions,"cell mismatch")
                        ensure(a["input"]>0 and a["output"]>=0 and a["stop"] in ("limit","eos","word"),"inference")
                        ensure(all(t["content"] in a["rendered"] for t in chat),"template omission")
                        sessions.add(a["session"])
                        ok=validate(a)
                        if index==0:
                            ensure(ok==(len(attempts)==1),"invalid retry")
                        if env=="native":
                            caps_ok &= a["input"]<=(768 if v else 256) and a["output"]<=a["cap"]
                        s[f"{a['cap']}_{a['stop']}"]+=1
                        s["input"]+=a["input"]
                        s["output"]+=a["output"]
                    ok=ok and a["text"].startswith(attempts[0]["text"])
                    if not ok:
                        issues.append([env,*cell])
                    s["cells"]+=1
                    s["valid"]+=int(ok)
                    if not v:
                        frames[(env,p,k)].add(a["rendered"])
                    history=a["text"] if ok else "[No completed answer]"
                    text=IDENTITY.sub("[redacted]",a["text"]) if ok else ""
                    s["redacted"]+=int(ok and text!=a["text"])
                    if text:
                        duplicates[text].add(p)
                    rows[env,*cell]=dict(text=text,ok=ok,flags=indicators(text,GRID[p][k],v),
                          tokens=sum(q["input"]+q["output"] for q in attempts),attempts=len(attempts),
                          input=sum(q["input"] for q in attempts),rendered=a["rendered"])
    if len(selected)==8 and len(environments)==4:
        ensure(set(files)=={f.name for f in DATA.iterdir()},"untracked or missing records")
        ensure(len(rows)==5440 and len(seeds)==4096,"incomplete grid")
    if "native" in environments:
        caps_ok &= max(rows["native",m,p,k,r,0]["tokens"]+rows["native",m,p,k,r,1]["tokens"]
                       for m in selected for p in range(16) for k in range(8) for r in range(2))<=C["pair_reserve"]
    summary=dict(count=len(rows),attempts=len(sessions),sources=stats,template_sha=template,
        unique_frames={e:dict(Counter(len(f) for (env,p,k),f in frames.items() if env==e)) for e in environments},
        issues=issues,repeated_strings=sum(len(v)>1 for v in duplicates.values()),
        quality=all(v["valid"]/v["cells"]>=.95 for v in stats.values()),token_guard=caps_ok,
        sha256=sha256(json.dumps(files,sort_keys=True).encode()).hexdigest())
    return rows,summary,files


if __name__=="__main__":
    print(json.dumps(read()[1],indent=2))
