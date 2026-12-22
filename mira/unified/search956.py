"""Open data card search. Store only a local tree index and public hashes."""
from . import survey as s,work,agent950 as ag
from .agent950 import ROOT,file,save,ensure,ex,re,src
from concurrent.futures import ThreadPoolExecutor
import subprocess
CACHE=ex.RUN/"search956.json"
REPORT=ROOT/"reports/search956.json"
def main(rest=False):
    prior=file(src.INDEX)
    old={a[0] for a in prior}
    previous=file(work.SURVEY)
    seen=old|{a[0] for a in previous}
    fresh={}
    for q in ("mlintern","neurips","repro","session","agent-log","traces","gemini-4","gpt-6","conversation","trajectories","codex","pi-agent"):
        try:items=s.hf("?search="+q+"&limit=500&sort=lastModified&direction=-1&full=true")
        except (OSError,ValueError,subprocess.SubprocessError):print("failed",q);continue
        for r in items:
            k=r["id"]
            lic=next((t[8:] for t in r["tags"] if t.startswith("license:")),"")
            if k in seen or r["gated"] or r["lastModified"][:7]<'2026-08':continue
            if not re.search("trace|session|conversation|trajectory|trajectories|agent.log|repro|mlintern|gemini-4|gpt-6",k,re.I):continue
            if lic in ("mit","cc-by-4.0","cc0-1.0","apache-2.0") and re.fullmatch(r"[\w.-]+/[\w.-]+",k) and re.fullmatch("[a-f0-9]{40}",r["sha"]):
                fresh[k]=(k,r["sha"],lic)
        print(q,len(fresh),flush=True)
    order=sorted(fresh.values(),key=lambda a:(not bool(re.search("mlintern|neurips|repro|gemini|gpt-6|codex|pi-session",a[0],re.I)),a))
    todo=order[300:850] if rest else order[:300]
    if rest:
        prior+=file(REPORT)["files"]
        old.update(a[0] for a in prior)
        previous=[]
    with ThreadPoolExecutor(4) as pool:
        rows=[r for r in pool.map(s.card,todo) if r]
        if rest:
            from .strict956 import disclosure
            rows=[r for r,b in zip(rows,pool.map(disclosure,[tuple(r[:2]) for r in rows])) if b]
    candidates=[]
    for k,v,lic,names,fs in rows+previous:
        if k in old:continue
        for i,(p,n,key) in enumerate(sorted(fs,key=lambda x:x[1])):
            candidates.append((not any(m.startswith(("gpt-6","gemini-4")) for m in names),not names,i,n,k,v,lic,key,p))
    used={a[4] for a in prior}
    chosen=[]
    total=0
    for _,_,_,n,k,v,lic,key,p in sorted(candidates):
        if key in used or total+n>(300000000 if rest else 600000000) or len(chosen)>=(350 if rest else 450):continue
        used.add(key)
        total+=n
        chosen.append([k,v,lic,n,key,p])
    print(len(todo),len(rows),len(chosen),total)
    cache=CACHE.with_name("search957.json") if rest else CACHE
    ensure(not cache.exists(),"cache")
    save(cache,chosen)
    ag.record(REPORT.with_name(cache.name),dict(cards=len(todo),passed=len(rows),size=total,files=[a[:5] for a in chosen],sha=work.digest(cache)))
if __name__=="__main__":work.guarded(main)
