"""Assemble paired sets. No user responses or private chat history."""
from collections import defaultdict, Counter
import json, hashlib, os
from .intake import source,BASE
from mira.single.maa_source import source as exposed
from mira.single.data import ROOT,clean,norm,dataset,ensure,digest,file,save
from mira.smoke import artifact,SOURCES

LABELS=("gpt","claude","gemini","mistral","llama")
CAP=192
PACK=BASE/"grid.json"
REPORT=ROOT/"reports/atlas-data.json"


def tokenizer():
    from tokenizers import Tokenizer
    return Tokenizer.from_file(str(artifact(SOURCES[0])/"tokenizer.json"))


def h(s):
    return hashlib.sha256(s.encode()).hexdigest()


def read():
    grid=defaultdict(dict)
    models={}
    groups=defaultdict(set)
    for f in ("id","domain","version","joint"):
        path=source(f) if f in ("id","domain") else exposed(f)
        with path.open(encoding="utf8") as stream:
            for line in stream:
                ensure(len(line)<65536,"long record")
                a=json.loads(line)
                seed,d,m,r=a["seed_id"],a["domain"],a["source"],a["role"]
                stage=a["split"] if f=="id" else f
                ensure(f!="id" or stage in ("train","val","test"),"ID split")
                expected=("academic","comment","news","wiki") if f in ("id","version") else ("patent","stackexchange")
                ensure(d in expected and r in (("train",) if f in ("id","domain") else
                       ("test-1","test-2","test-3")),"domain or role")
                ensure(f=="id" or a["split"]=="test","split")
                ensure(models.setdefault(r+"/"+m,a["model"])==a["model"],"version")
                block=grid[stage,d,seed]
                ensure((r,m) not in block and m in LABELS,"duplicate")
                block[r,m]=clean(a["text"] or "")
                groups[stage,d].add(seed)
    totals=Counter(k[0] for k in grid)
    ensure(totals==dict(train=29952,val=1998,test=1997,domain=1494,version=1980,joint=1441),"grid")
    for (stage,d,seed),g in grid.items():
        ensure(len(g)==(15 if stage in ("version","joint") else 5),"paired")
    return grid,groups,models


def main():
    if PACK.exists():
        ensure(digest(PACK)==file(REPORT)["sha256"],"pack")
        return
    grid,groups,models=read()
    out=[]
    overlap=Counter()
    used={}
    seen={}
    def add(split,domain,seed,role,label,t):
        out.append([split,domain,h(seed),role,label,t])
    for stage,n in (("test",50),("domain",150),("version",20),("joint",20),("val",80),("train",250)):
        for st,d in sorted(groups):
            if st!=stage:
                continue
            i=0
            for seed in sorted(groups[st,d],key=lambda k:h("64103/"+k)):
                block=grid[st,d,seed]
                split=("fusion" if i<40 else "cal") if st=="val" else st
                hashes={h(norm(t)) for t in block.values() if t}
                cross=any(q in seen and split!=seen[q] for q in hashes) or seed in used
                if cross:
                    overlap[split]+=1
                    if st in ("train","val"):
                        continue
                if st in ("train","val") and not all(block.values()):
                    overlap[split+"_invalid"]+=1
                    continue
                used[seed]=split
                for q in hashes:
                    seen[q]=split
                for r in sorted({r for r,m in block}):
                    for j,m in enumerate(LABELS):
                        add(split,d,seed,r,j,block[r,m])
                i+=1
                if i==n:
                    break
            ensure(i==n,"budget")
    del grid
    x,y,s,k,domains=dataset()
    for d in sorted(set(domains[s=="novel"])):
        ix=(s=="novel")&(domains==d)
        for t,j,key in list(zip(x[ix],y[ix],k[ix]))[:180]:
            ensure(h(norm(t)) not in seen or seen[h(norm(t))] not in ("train","cal","fusion"),"external overlap")
            add("stress",str(d),str(key),"external",(0,0,1,1,5,6)[j],str(t))
    tok=tokenizer()
    stats=defaultdict(Counter)
    for row,enc in zip(out,tok.encode_batch([r[5] for r in out],add_special_tokens=False),strict=True):
        v=stats[row[0]+"/"+str(row[4])]
        v.update(n=1,capped=int(len(enc.ids)>CAP),invalid=int(not enc.ids),masked=int("[masked]" in row[5]))
        row.append(enc.ids[:CAP])
        row.append(row[5][:enc.offsets[CAP-1][1]] if len(enc.ids)>CAP else row[5])
    counts=Counter(r[0] for r in out)
    ensure(counts==dict(train=5000,fusion=800,cal=800,test=1000,domain=1500,version=1200,joint=600,stress=540),"sizes")
    save(PACK,out)
    save(REPORT,dict(sha256=digest(PACK),counts=counts,stats=stats,models=models,overlap=overlap))
    print(counts,overlap)


def rows():
    ensure(digest(PACK)==file(REPORT)["sha256"],"dataset")
    return file(PACK)


if __name__=="__main__":
    main()
