"""Revalidate candidate files and disclosures before any evaluation."""
from . import collect956 as c,validate944 as v
from .collect956 import s,ag,ROOT,ex,work,ensure,file,src,ThreadPoolExecutor,np,Counter,threadpool_limits,digest
import re
ART=ex.RUN/"strict956.npz"
REPORT=ROOT/"reports/strict956.json"

def disclosure(pair):
    k,rev=pair
    text=work.get(work.HF+"datasets/"+k+"/raw/"+rev+"/README.md",150000).decode().lower()
    if re.search(r"\b(not|no|without|never|non|un)[ -]?(?:been )?(?:redact|scrub|saniti[sz]|anonymi[sz])",text):return False
    return bool(re.search(r"\b(redacted|scrubbed|saniti[sz]ed|anonymi[sz]ed|pii (?:was )?removed)\b",text))

def main():
    bank=ag.run.load(c.ART,c.REPORT)
    ids=bank["ids"]
    ensure(digest(s.CACHE)==file(s.REPORT)["sha"],"index")
    files=[a for a in file(s.CACHE) if a[4] in set(ids[:,2])]
    ensure(sum(a[3] for a in files)<=380000000,"budget")
    pairs=sorted(set(tuple(a[:2]) for a in files))
    with ThreadPoolExecutor(4) as pool:
        allowed=dict(zip(pairs,pool.map(disclosure,pairs)))
        items=[a for a in files if allowed[tuple(a[:2])]]
        good=set()
        for a,(audit,rows) in zip(items,pool.map(v.fetch,items)):
            ensure(not audit["unavailable"],"missing")
            good.update((a[4],tier,m,ex.token(t)) for tier,m,t in rows)
    ix=np.array([tuple(a[2:]) in good for a in ids])
    ids=ids[ix]
    old=[r[0] for r in file(src.INDEX)]
    owners={k.split("/")[0] for k in old}
    papers=set().union(*(src.refit.paper(k) for k in old))
    out=dict(files=len(files),checked=len(items),counts=Counter(ids[:,4].tolist()),
        projects=Counter(ids[:,1].tolist()),owner_overlap=sum(str(k).split("/")[0] in owners for k in ids[:,1]),
        paper_overlap=sum(bool(src.refit.paper(k)&papers) for k in ids[:,1]))
    if len(ids):
        ag.persist(ART,ids=ids,x=bank["x"][ix])
        out["sha"]=digest(ART)
    ag.record(REPORT,out)
    print(out)
if __name__=="__main__":work.guarded(main)
