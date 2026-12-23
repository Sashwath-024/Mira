"""Study 974 test: replies outside the reference file, scored with the locked weights and cut-offs.

    python -m mira.ask.test974 dubias            (a clone with its history)
"""
import json,re,subprocess,sys
from collections import defaultdict
from pathlib import Path
import numpy as np
from . import screen973 as q,decide as d

REF="data/unified_reference.jsonl"
def git(repo,*a):return subprocess.run(["git","-C",repo,*a],capture_output=True,text=True,encoding="utf-8",check=True).stdout
def usable(text,n):
    a=q.numbers(text)[:n];return a if len(a)>=max(80,.55*n) else None

def label(m):
    """Current names for labels the source later respelled."""
    m=m.split("/")[-1].lower();m=re.sub(r"-20\d{6}$","",m);return re.sub(r"^(claude-[a-z]+-\d)-(\d)$",r"\1.\2",m)

def rows(text):
    """(model, batch, prompt setting, count, reply) from either layout of the reference file."""
    for l in filter(None,text.split("\n")):
        r=json.loads(l)
        if "samples" in r:
            m=r["request"]["model"] or "";m="gpt-6.1-sol" if m.endswith("gpt-6.1-sol") else r["model"]["id"]
            for s in r["samples"]:yield label(m),r["source"]["channel"]+" "+str(r["request"].get("reasoning_effort")),s["condition"],s["expected_count"],s["text"]
        else:yield label(r["model_id"]),str(r.get("provider"))+" "+str(r.get("source")),r["condition_id"],r["requested_count"],r.get("text") or r.get("output") or r.get("response") or ""

def retired(repo):
    seen={tuple(a) for *_,n,t in rows((Path(repo)/REF).read_text(encoding="utf-8")) if (a:=usable(t,n))};out=defaultdict(list)
    for h in git(repo,"log","--format=%h","--",REF).split():
        for m,b,c,n,t in rows(git(repo,"show",f"{h}:{REF}")):
            a=usable(t,n)
            if a and tuple(a) not in seen:seen.add(tuple(a));out[m,b,c].append(a)
    return out

def held(repo):
    out=defaultdict(list);seen=set()
    for l in (Path(repo)/"holdout/samples.jsonl").read_text(encoding="utf-8").splitlines():
        r=json.loads(l)
        if r["status"]!="accepted" or not r.get("text"):continue
        a=usable(r["text"],r["expected_count"])
        if a and tuple(a) not in seen:
            seen.add(tuple(a));q0=r.get("request") or {};e=q0.get("reasoning_effort") or (q0.get("reasoning") or {}).get("effort")
            out[label(r["model"]),str(e),r["group_id"]].append(a)
    return out

def score(sets):
    p=json.loads(d.MODEL.read_text());cuts=json.loads(d.CUTS.read_text());W=np.array(p["weights"]);b=np.array(p["bias"]);out={}
    for k in (1,2,3):
        R=[]
        for (m,_,_),v in sorted(sets.items()):
            z=np.array([q.features(a) for a in v])@W+b
            for j in range(0,len(v)-k+1,k):R.append((m,d.join(p["models"],z[j:j+k].mean(0))))
        c=cuts[str(k)];cut=(c["gap"],c["margin"],c["rival"]);by=defaultdict(list)
        for y,s in R:
            kind,names=d.answer(s,*cut);by[y].append(kind if kind=="unknown" else kind+(" right" if d.right(kind,names,y) else " wrong: "+", ".join(names)))
        L=[r for r in R if r[0] in q.TARGETS]
        out[k]=dict(groups=len(R),answers={a:dict(sorted(v.items())) for a,v in d.tally(R,*cut).items()},forced_exact=[sum(max((m for m in s if m in d.LISTED),key=s.get)==q.TWINS.get(y,y) for y,s in L),len(L)],
            models={y:{a:v.count(a) for a in sorted(set(v))} for y,v in sorted(by.items())})
    return out

if __name__=="__main__":
    repo=sys.argv[1];out={"separate evaluation set":score(held(repo)),"replaced batches":score(retired(repo))}
    (Path(__file__).parents[2]/"reports/test974.json").write_text(json.dumps(out,indent=1)+"\n")
    for a,r in out.items():
        for k,v in r.items():
            print(a,k,"groups",v["groups"],"forced",v["forced_exact"]);[print("   ",w,x) for w,x in v["answers"].items()]
        print(json.dumps({y:v for y,v in r[3]["models"].items() if y in q.TARGETS}))
