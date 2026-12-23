"""Never train on test prompts or on new outside releases."""
from . import speech959 as a,native959 as n
from .speech959 import ag,ex,ROOT,work,json,ensure,file,np,Counter,digest,ThreadPoolExecutor,threadpool_limits,re
ART=ex.RUN/"control961.npz"
REPORT=ROOT/"reports/control961.json"
MODELS=("gpt-5.5","gpt-5.6-sol","gemini-3.6-flash","gemini-3.7-flash","gemini-3.8-flash","claude-opus-4.8","claude-sonnet-4.6")

def parse(row,name,c):
    r=row.get("response") or {}
    if isinstance(r,dict):
        native=name.split("/")[1].replace(".","-")
        if name.startswith("anthropic/") and row.get("api_model")==native==r.get("model"):
            row=dict(row,api_model=name,response=dict(r,model=name))
        elif re.fullmatch(re.escape(name)+r"-\d{8}",r.get("model") or "") and row.get("api_model")==name:
            c["dated"]+=1
            row=dict(row,response=dict(r,model=name))
    return n.parse(row,name,c)

def main():
    tree=json.loads(work.get("https://api.github.com/repos/"+a.K+"/git/trees/"+a.REV+"?recursive=1",12000000))
    ensure(tree["sha"]==a.REV and not tree["truncated"],"tree")
    paths={b["path"]:b for b in tree["tree"]}
    pairs=[(m,paths["responses/us_hard_"+a.slug(m).replace("/","_")+".jsonl"]) for m in MODELS]
    ensure(sum(b["size"] for m,b in pairs)<=150000000 and all(b["mode"]=="100644" for m,b in pairs),"scope")
    seen=ag.team.protect()
    for source in (ag.team,a.q.d,a.q.n,a.q.p,a.q.prior,a.q,a.sol958,n):
        seen.update(ag.run.load(source.ART,source.REPORT)["ids"][:,5])
    ids=[]
    ts=[]
    counts=Counter()
    audit={}
    with ThreadPoolExecutor(3) as pool:
        for m,rows,c in pool.map(lambda pair:a.fetch(pair,parse),pairs):
            audit[m]=c
            freq=Counter(r[2] for r in rows)
            for split,g,rid,t in sorted(rows,key=lambda r:ag.h(r[1]+r[2])):
                if split!="train" or freq[rid]!=1:continue
                tok=ex.token(t)
                if not tok or tok in seen:continue
                seen.add(tok)
                ids.append((split,"control",g,"stop",m,tok))
                ts.append(t)
                counts[m]+=1
                if counts[m]>=650:break
    print(counts,flush=True)
    ensure(len(counts)>=2,"coverage")
    ag.persist(ART,ids=np.asarray(ids),x=np.vstack([a.src.features(ts[i:i+256]) for i in range(0,len(ts),256)]))
    ag.record(REPORT,dict(counts=counts,sha=digest(ART),pins={m:b["sha"] for m,b in pairs},audit=audit))
if __name__=="__main__":
    with threadpool_limits(1):work.guarded(main)
