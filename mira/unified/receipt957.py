"""Require response evidence, including for one-turn context logs."""
from . import strict956 as prior
from .strict956 import ag,work,src,Counter,ensure,file,digest,ex,ROOT,s,np,ThreadPoolExecutor,v,threadpool_limits
from .collect956 import p,d,n
import subprocess
ART=ex.RUN/"receipt957.npz"
REPORT=ROOT/"reports/receipt957.json"

def parse(data):
    audit=Counter()
    if any(r.get("type")=="turn_context" for r in data):
        audit["context_files"]+=1
        evidence=[]
        last_final=[]
        for r in data:
            a=r.get("payload") or {}
            if r.get("type")=="response_item" and a.get("role")=="assistant" and a.get("phase")=="final_answer":
                last_final=[a[k] for k in ("model","model_id","model_slug") if a.get(k)]
                evidence=[]
            elif r.get("type")=="token_usage_record":
                evidence.extend(a[k] for k in ("model","model_id","model_slug") if a.get(k))
        evidence.extend(last_final)
        if not evidence:return audit,[]
        audit["receipt_files"]+=1
        row=src.matched.codex(data,True)
        if row and row[1] and all(work.release(m)==row[0] for m in evidence):
            return audit,[("receipt",*row)]
        return audit,[]
    if any(isinstance(r.get("event"),dict) for r in data):
        audit,rows=src.parse(data)
        out=[]
        for tier,m,t in rows:
            z=src.matched.clean(t)
            if z:out.append((tier,m,z))
            else:audit["mask_failed/"+m]+=1
        return audit,out
    return v.strict(data)

def fetch(a):
    try:return work.download(a,parse)
    except (OSError,subprocess.SubprocessError):return Counter(unavailable=1),[]

def main():
    files=[]
    for name in ("search956.json","search957.json"):
        path=s.CACHE.with_name(name)
        ensure(digest(path)==file(s.REPORT.with_name(name))["sha"],"pin")
        files.extend(file(path))
    ensure(sum(a[3] for a in files)<=511000000,"budget")
    skip=ag.team.protect()
    for source in (ag.team,d,n,p,prior):
        skip.update(ag.run.load(source.ART,source.REPORT)["ids"][:,5])
    audit=Counter()
    rows=[]
    ts=[]
    pairs=sorted(set(tuple(a[:2]) for a in files))
    with ThreadPoolExecutor(4) as pool:
        allowed=dict(zip(pairs,pool.map(prior.disclosure,pairs)))
        audit["neon_card_ok"]=int(any(k.startswith("pilot4532/") and ok for (k,vv),ok in allowed.items()))
        items=[a for a in files if allowed[tuple(a[:2])]]
        print(len(items),flush=True)
        for i,(a,(counter,answers)) in enumerate(zip(items,pool.map(fetch,items))):
            audit.update(counter)
            for tier,m,t in answers:
                if tier not in ("message","linked","receipt") or not work.release(m):continue
                tok=ex.token(t)
                if not tok or tok in skip:continue
                skip.add(tok)
                rows.append(("eval",a[0],a[4],tier,m,tok))
                ts.append(t)
            if i%100==0:print(i,len(ts),flush=True)
    out=dict(audit=audit,counts=Counter(a[4] for a in rows),projects=Counter(a[1] for a in rows),tiers=Counter(a[3] for a in rows))
    if rows:
        ag.persist(ART,ids=np.asarray(rows),x=src.features(ts))
        out["sha"]=digest(ART)
    ag.record(REPORT,out)
    print(out["counts"])
if __name__=="__main__":
    with threadpool_limits(1):work.guarded(main)
