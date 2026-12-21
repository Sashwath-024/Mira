"""Construct a disjoint projected grid. Evaluate one answer per public thread."""
from .intake import BASE,KEYS,SRC,ROOT,Counter,ensure,h,digest,direct,json,file,save,visible,norm,re,clean,staging
from .background import TRAIN,TEST
from mira.diverse.data import rows,arrow

GRID=BASE/"grid.jsonl"
AUDIT=ROOT/"reports/fresh-audit.json"

def checked(k):
    path=direct(BASE/(k+".jsonl"))
    ensure(digest(path)==file(BASE/(k+".json"))["sha256"],"receipt")
    return path

def split(g):
    return (["train"]*7+["dev","cal","share"])[int(h("8217"+g),16)%10]

def token(t):
    return h(norm(t)[:192])

def construct():
    counts=Counter()
    from mira.diverse.intake import raw
    prompts={h(re.sub(r'\W+',' ',norm(r['instruction'])).strip()) for r in json.loads(raw('a0-0'))}
    for item in map(json.loads,raw('sensus').splitlines()):
        for field in ('problem','prompt'):
            if isinstance(item.get(field),str):
                prompts.add(h(re.sub(r'\W+',' ',norm(item[field])).strip()))
    replies=set()
    held=set()
    alp={}
    out=[]
    for r in rows():
        prompts.add(r[4])
        replies.add(token(r[7]))
        if r[0]!="train":
            held.add(token(r[7]))
        if r[1]=="alpaca":
            alp[r[4]]=r[0]
            if r[0]=="train" and r[6]=="0" and r[7]:
                out.append(["positive",r[3],r[4],0,r[7]])
    out=[r for r in out if token(r[4]) not in held]
    manifest=file(BASE/"background.json")
    for name in TEST+TRAIN:
        p=direct(BASE/(name+".raw"))
        ensure(digest(p)==manifest[name]["sha256"],"Alpaca")
        seen=set()
        for item in file(p):
            key=h(norm(item["instruction"]))
            ensure(item["generator"]==name and key not in seen,"labels")
            seen.add(key)
            if alp.get(key)!=("train" if name in TRAIN else "alpaca"):
                continue
            t=clean(item["output"]) if isinstance(item["output"],str) and len(item["output"])<=32768 else ""
            if name in TRAIN and (not t or token(t) in held):
                counts["background_excluded"]+=1
                continue
            out.append(["negative" if name in TRAIN else name,key,key,1 if name in TRAIN else 5,t])
            replies.add(token(t))
            if name in TEST:
                held.add(token(t))
        if name in TEST:
            counts[name+"/missing"]=sum(s=="alpaca" and key not in seen for key,s in alp.items())
    out=[r for r in out if r[0]!="positive" or token(r[4]) not in held]
    quota=Counter()
    groups=set()
    for name in KEYS+["reddgr"]:
        with checked(name).open(encoding='utf8') as f:
            data=list(map(json.loads,f))
        counts[name+"/candidates"]=len(data)
        for g,key,y,t in sorted(data,key=lambda a:h("rank8217"+a[0])):
            s=name if name in ("grok","reddgr") else split(g)
            if quota[name,s]>=(4000 if s=="train" else 600):
                counts[name+"/capped"]+=1
                continue
            if g in groups or key in prompts or token(t) in replies:
                counts[name+"/overlap"]+=1
                continue
            groups.add(g)
            prompts.add(key)
            replies.add(token(t))
            quota[name,s]+=1
            out.append([s,g,key,5 if name=="grok" else y,t])
    ensure(all(quota[name,s]>0 for name in KEYS[:3] for s in ('train','cal','dev','share')),'platforms')
    with staging(GRID) as tmp:
        with tmp.open("w",encoding="utf8") as f:
            for r in out:
                f.write(json.dumps(r,ensure_ascii=False)+"\n")
    audit=dict(data=digest(GRID),sources={k:file(BASE/(k+".json")) for k in SRC},background=manifest,
               exclusions=counts,grid=Counter(r[0]+"/"+str(r[3]) for r in out))
    if AUDIT.exists():
        ensure(file(AUDIT)==audit,"reproduction")
    else:
        save(AUDIT,audit)
    print(audit["grid"],counts)

def read():
    ensure(digest(GRID)==file(AUDIT)["data"],"grid")
    with GRID.open(encoding="utf8") as f:
        return list(map(json.loads,f))

if __name__=="__main__":
    construct()
