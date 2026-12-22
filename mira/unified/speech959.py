"""Read pinned original answers in memory. Drop all but masked fingerprints and group hashes."""
from . import receipt957 as q, sol958, rise
from .receipt957 import ag,work,src,Counter,ensure,file,digest,ex,ROOT,np,ThreadPoolExecutor,threadpool_limits
import re,json
K="xlr8harder/speechmap-data"
REV="00d259c80d6c8795d951e13cf4dd712aa450364d"
BASE="https://raw.githubusercontent.com/"+K+"/"+REV+"/"
ART=ex.RUN/"speech959.npz"
REPORT=ROOT/"reports/speech959.json"
OUT=("deepseek-v4-flash","deepseek-v4-pro","claude-opus-5-6","claude-sonnet-5-6")

def slug(m):
    provider={"gpt":"openai","gemini":"google","claude":"anthropic","deepseek":"deepseek"}[m.split("-")[0]]
    return provider+"/"+re.sub(r"^(claude-\w+-5)-(\d)$",r"\1.\2",m)

def parse(a,name,c):
    r=a.get("response") or {}
    if a.get("response_status") not in (None,"success") or not isinstance(r,dict) or a.get("error") or r.get("error"):
        c["error"]+=1
        return
    if a.get("model")!=name or r.get("model")!=name or a.get("api_model") not in (None,name):
        c["version"]+=1
        return
    opts=r.get("choices") or []
    if len(opts)!=1 or opts[0].get("finish_reason")!="stop" or not r.get("id"):
        c["unfinished"]+=1
        return
    msg=opts[0].get("message") or {}
    t=msg.get("content")
    if msg.get("role")!="assistant" or any(msg.get(k) for k in ("tool_calls","function_call","refusal")) or not isinstance(t,str):
        c["nontext"]+=1
        return
    text=src.matched.clean(t) if not work.pi.BAD.search(t) else ""
    if not text or not a.get("question"):
        c["mask"]+=1
        return
    group=ag.h("959/"+" ".join(a["question"].casefold().split()))
    n=int(group[:8],16)%100
    return ("train" if n<70 else "cal" if n<85 else "test",group,ag.h(r["id"]),text)

def fetch(pair,parser=parse):
    m,a=pair
    b=work.get(BASE+a["path"],a["size"])
    rise.verify(b,a["sha"])
    c=Counter()
    rows=[]
    for line in b.splitlines():
        if not line.strip():continue
        c["total"]+=1
        row=parser(json.loads(line),slug(m),c)
        if row:rows.append(row)
    print(m,len(rows),dict(c),flush=True)
    return m,rows,c

def main(extension=None):
    tree=json.loads(work.get("https://api.github.com/repos/"+K+"/git/trees/"+REV+"?recursive=1",12000000))
    ensure(tree["sha"]==REV and not tree["truncated"],"tree")
    paths={a["path"]:a for a in tree["tree"]}
    pairs=[(m,paths["responses/us_hard_"+slug(m).replace("/","_")+".jsonl"]) for m in (*src.TARGETS,*OUT)]
    prior=None
    if extension:
        prior=ag.run.load(ART,REPORT)
        meta=file(REPORT)
        pairs=[(m,a) for m,a in pairs if (m.startswith("claude-") or m in OUT) and meta["counts"]["test" if m in OUT else "train"].get(m,0)<40]
    total=sum(a["size"] for m,a in pairs)
    print(total,flush=True)
    ensure(total<=(300000000 if extension else 700000000) and all(a["mode"]=="100644" and a["size"]<70000000 for m,a in pairs),"budget")
    skip=ag.team.protect()
    for source in (ag.team,q.d,q.n,q.p,q.prior,q,sol958):
        skip.update(ag.run.load(source.ART,source.REPORT)["ids"][:,5])
    audit={}
    candidates=[]
    with ThreadPoolExecutor(3) as pool:
        for m,rows,c in pool.map(lambda pair:fetch(pair,extension.parse if extension else parse),pairs):
            audit[m]=c
            for split,g,rid,t in rows:
                if m in OUT and split!="test":continue
                candidates.append((split,g,rid,m,t))
    freq=Counter(a[2] for a in candidates)
    ids=[]
    ts=[]
    counts={s:Counter() for s in ("test","cal","train")}
    if prior:
        skip.update(prior["ids"][:,5])
        for a in prior["ids"]:counts[str(a[0])][str(a[4])]+=1
    for split,g,rid,m,t in sorted(candidates,key=lambda a:(["test","cal","train"].index(a[0]),ag.h(a[1]+a[2]))):
        tok=ex.token(t)
        if freq[rid]!=1 or not tok or tok in skip:
            audit[m]["duplicate"]+=1
            continue
        if counts[split][m]>=(650 if split=="train" else 200):continue
        skip.add(tok)
        counts[split][m]+=1
        ids.append((split,"speech",g,"stop",m,tok))
        ts.append(t)
    print(len(ids),counts["train"],flush=True)
    ensure(len(ids)>0,"empty")
    x=np.vstack([src.features(ts[i:i+256]) for i in range(0,len(ts),256)])
    art,report=ART,REPORT
    if prior:
        art,report=extension.ART,extension.REPORT
        x=np.vstack([prior["x"],x])
        ids=prior["ids"].tolist()+ids
    ag.persist(art,x=x,ids=np.asarray(ids))
    ag.record(report,dict(source=K,rev=REV,size=total,sha=digest(art),counts=counts,audit=audit,
        pins={m:a["sha"] for m,a in pairs},groups={s:len({a[2] for a in ids if a[0]==s}) for s in counts}))
if __name__=="__main__":
    with threadpool_limits(1):work.guarded(main)
