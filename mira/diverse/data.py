"""Project to visible text only. Publish counts, no original prompts or answers."""
from collections import Counter,defaultdict
import json,hashlib
from .intake import ROOT,BASE,MANIFEST,ALABELS,raw,digest,file,save,direct,ensure
from .extra import arrow,MODELS,RECEIPT
from mira.single.data import norm,clean,dataset
from mira.single.external import BASE as OLD,VERSIONS
from mira.atlas.data import rows as earlier,tokenizer,source,LABELS,CAP
from mira.storage import staging

GRID=BASE/"study.jsonl"
REPORT=ROOT/"reports/diverse-data.json"
SEED=71291
SENS=("astra","sol61","sol62","fable","opus","gemini","qwen27-untuned")
PARTS=("train","dev","cal")
AUDIT=Counter()
PROMPTS=set()


def h(s):
    return hashlib.sha256(s.encode()).hexdigest()


def checked(k):
    p=direct(BASE/(k+".raw" if k in ("groups","models") else k+".json"))
    ensure(digest(p)==file(RECEIPT)[k]["sha256"],"input")
    return p


def row(split,pub,task,group,key,y,version,t):
    valid=isinstance(t,str) and len(t)<=32768
    t=clean(t) if valid else ""
    if not t:
        AUDIT["invalid/"+split+"/"+pub]+=1
    return [split,pub,task,h(str(group)),h(str(key)),y,version,t]


def tests():
    cases={}
    for item in map(json.loads,checked("groups").read_bytes().splitlines()):
        for v in item["variants"]:
            PROMPTS.add(h(norm(str(v["problem"]))))
            cases[item["group_id"]+":"+v["variant_id"]]=item["group_id"]
    ensure(len(cases)==884 and len(set(cases.values()))==343,"groups")
    identities={m["id"]:m["label"] for m in file(checked("models"))["models"]}
    ensure(all(identities[k].lower().startswith(l) for k,l in zip(SENS,("gpt",)*3+("claude",)*2+("gemini","qwen"))),"labels")
    done=set()
    for item in map(json.loads,raw("sensus").splitlines()):
        m=item["model"]
        if m not in SENS:
            continue
        key=item["case_id"]
        ensure((key,m) not in done and key in cases,"case")
        done.add((key,m))
        AUDIT["sensus/"+item["state"]]+=1
        yield row("sensus","sensus","tutor",cases[key],key,(0,0,0,1,1,2,5)[SENS.index(m)],m,
                  item.get("reply","") if item["state"]!="infra_failed" else "")
    ensure(len(done)==884*7,"incomplete")
    for r in map(json.loads,raw("memory").splitlines()):
        for j,m in enumerate(("gpt","claude")):
            ensure(r[m+"_model"].startswith(m),"memory label")
            yield row("memory","memory","recall",r["conversation_id"],r["qid"],j,m,r[m+"_answer"])
    jdata=[{str(r["id"]):r for r in json.loads(raw("j"+str(i)))} for i in range(4)]
    ensure(len(jdata[0])==100 and all(t.keys()==jdata[0].keys() for t in jdata),"thesis")
    for k in sorted(jdata[0]):
        AUDIT["julis/prompt_variants"]+=int(len({norm(a[k]["prompt"]) for a in jdata})!=1)
        for i,a in enumerate(jdata):
            PROMPTS.add(h(norm(a[k]["prompt"])))
            yield row("julis","julis","sk",k,k,(0,1,2,6)[i],str(i),a[k]["model_answer"])
    p=OLD/"external.json"
    ensure(digest(p)==file(ROOT/"reports/single-external-source.json")["sha256"],"Mer")
    a=file(p)
    ensure(a["versions"]==VERSIONS and len(a["answers"])==93,"Mer labels")
    for i,answer in enumerate(a["answers"]):
        for j,t in enumerate(answer[1:]):
            yield row("mer","mer",answer[0],i,i,int(j>=2),VERSIONS[j],t)


def alpaca():
    cols={}
    for y,labels in enumerate(ALABELS):
        for j,label in enumerate(labels):
            a=json.loads(raw(f"a{y}-{j}"))
            ensure(all(r["generator"]==label for r in a),"source")
            cols[y,j]={norm(r["instruction"]):r["output"] for r in a}
    keys=set(cols[0,0])
    ensure(len(keys)==805 and all(set(col)==keys for col in cols.values()),"instructions")
    for i,k in enumerate(sorted(keys,key=lambda s:h(f"{SEED}/"+s))):
        s="alpaca" if i<100 else "dev" if i<160 else "cal" if i<220 else "train"
        if s in PARTS and h(k) in PROMPTS:
            AUDIT["alpaca/prompt_collision"]+=1
            continue
        for (y,j),v in cols.items():
            if (s!="train" and j) or (s!="alpaca" and y>=5):
                continue
            yield row(s,"alpaca","instructions",k,k,y,str(j),v[k])


def maa():
    used=set()
    for s,d,k,r,y,t,*_ in earlier():
        used.add(k)
        if s in ("train","cal","fusion","domain"):
            yield row("dev" if s=="fusion" else s,"maa",d,k,k,y,"base",t)
    blocks=defaultdict(dict)
    with source("id").open(encoding="utf8") as f:
        for line in f:
            r=json.loads(line)
            k=r["seed_id"]
            if r["split"]=="train" and h(k) not in used:
                blocks[r["domain"],k][LABELS.index(r["source"])]=r["text"]
    for d in sorted({key[0] for key in blocks}):
        keys=sorted([key[1] for key in blocks if key[0]==d],key=lambda s:h("64103/"+s))
        for k in keys[:1000]:
            for y in range(5):
                yield row("train","maa",d,k,k,y,"extra",blocks[d,k][y])


def partial():
    _,_,s,k,d=dataset()
    allowed=set(k[s=="fit"])
    previous=set(d)
    for task in sorted(file(RECEIPT)):
        if task in ("groups","models"):
            continue
        data=file(checked(task))["records"]
        keys=set.intersection(*(set(v) for v in data.values()))
        for key in sorted(keys):
            if task in previous and task+"/"+key not in allowed:
                continue
            for y,models in enumerate(MODELS):
                for ver,m in enumerate(models):
                    if m in data:
                        yield row("train","desai",task,task+key,task+key,y,str(ver),data[m][key])
    pa,pq=arrow()
    a=pq.ParquetFile(pa.BufferReader(raw("neuro")),thrift_string_size_limit=2000000,thrift_container_size_limit=100000)
    ensure(a.metadata.num_rows==17943,"neuro")
    groups=defaultdict(dict)
    for r in a.read(columns=["task_id","model","framing","condition","iteration","response"]).to_pylist():
        k=r["task_id"],r["condition"],r["framing"],r["iteration"]
        j=("gpt4","claude","gemini").index(r["model"])
        ensure(j not in groups[k],"neuro duplicate")
        groups[k][j]=r["response"]
    for k,v in sorted(groups.items()):
        if len(v)!=3:
            AUDIT["neuro/unpaired_rows"]+=len(v)
            continue
        for y in range(3):
            yield row("train","neuro",k[0],k[0],k,y,"role",v[y])


def rows():
    ensure(digest(GRID)==file(REPORT)["sha256"],"study")
    with GRID.open(encoding="utf8") as f:
        for line in f:
            yield json.loads(line)


def main():
    tok=tokenizer()
    groups=defaultdict(list)
    for fn in (tests,alpaca,maa,partial):
        for r in fn():
            groups[r[0],r[1],r[4]].append(r)
        print(fn.__name__,len(groups),flush=True)
    blocked=set()
    spans=set()
    counts=Counter()
    seen=set()
    with staging(GRID) as tmp,tmp.open("w",encoding="utf8",newline="") as out:
        for role in ("assessment","cal","dev","train"):
            new=set()
            prefixes=set()
            for (s,pub,key),block in groups.items():
                if (s if s in PARTS else "assessment")!=role:
                    continue
                fitting=s in PARTS
                if fitting and not all(r[7] for r in block):
                    AUDIT["unusable_blocks/"+pub]+=1
                    continue
                hashes=set()
                prefix=set()
                for r in block:
                    t=r[7]
                    q=h(norm(t))
                    short=len(t.split())<20
                    if short:
                        if q in blocked:
                            AUDIT["generic_collision/"+pub]+=1
                    else:
                        hashes.add(q)
                    # Short texts cannot reach 192 tokens unless exceptionally dense.
                    ids=tok.encode(t,add_special_tokens=False).ids if len(t)>=192 or pub in ("maa","alpaca") or not fitting else []
                    if len(ids)>=CAP:
                        prefix.add(h(str(ids[:CAP])))
                    if (not fitting or s!="train" or pub=="alpaca" or (pub=="maa" and r[6]=="base")):
                        r.append(ids[:CAP])
                if fitting and (hashes&blocked or prefix&spans or (pub,key) in seen):
                    AUDIT["quarantined_blocks/"+pub]+=1
                    continue
                seen.add((pub,key))
                for r in block:
                    counts[s+"/"+pub+"/"+str(r[5])]+=1
                    out.write(json.dumps(r,ensure_ascii=False)+"\n")
                    new.add(h(norm(r[7])))
                prefixes.update(prefix)
            blocked.update(new)
            spans.update(prefixes)
    receipt=dict(counts=counts,audit=AUDIT,sha256=digest(GRID),inputs=[digest(MANIFEST),digest(RECEIPT)])
    if REPORT.exists():
        ensure(receipt==file(REPORT),"drift")
    else:
        save(REPORT,receipt)
    print(counts,AUDIT)


if __name__=="__main__":
    main()
