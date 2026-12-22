"""New open projects, development evaluation only."""
from . import search956 as s, project953 as p, delta951 as d, neon952 as n
from .search956 import ag,ROOT,ex,work,ensure,file,src,ThreadPoolExecutor
from .agent950 import np,Counter,threadpool_limits,digest
ART=ex.RUN/"collect956.npz"
REPORT=ROOT/"reports/collect956.json"

def main():
    manifest=file(s.REPORT)
    ensure(digest(s.CACHE)==manifest["sha"],"index")
    files=file(s.CACHE)
    ensure([a[:5] for a in files]==manifest["files"] and sum(a[3] for a in files)<=600000000,"scope")
    skip=ag.team.protect()
    for source in (ag.team,d,n,p):
        skip.update(ag.run.load(source.ART,source.REPORT)["ids"][:,5])
    rows=[]
    texts=[]
    audit=Counter()
    with ThreadPoolExecutor(4) as pool:
        for i,(item,(counts,answers)) in enumerate(zip(files,pool.map(src.fetch,files))):
            audit.update(counts)
            for tier,m,t in answers:
                if tier not in ("linked","message") or (m not in src.TARGETS and work.release(m)!=m):
                    audit["excluded"]+=1
                    continue
                tok=ex.token(t)
                if not tok or tok in skip:
                    audit["duplicate"]+=1
                    continue
                skip.add(tok)
                rows.append(("eval",item[0],item[4],tier,m,tok))
                texts.append(t)
            if i%50==0:print(i,len(rows),flush=True)
    out=dict(audit=audit,counts=Counter(a[4] for a in rows),projects=Counter(a[1] for a in rows),
             tiers=Counter(a[3] for a in rows),files=len(set(a[2] for a in rows)))
    if rows:
        ag.persist(ART,x=src.features(texts),ids=np.asarray(rows))
        out["sha"]=digest(ART)
    ag.record(REPORT,out)
    print(out["counts"])
if __name__=="__main__":
    with threadpool_limits(1):work.guarded(main)
