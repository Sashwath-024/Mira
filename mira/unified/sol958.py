"""Pinned public coding runs, evaluation only."""
import re,json
from . import receipt957 as q
from .receipt957 import ag,work,src,Counter,ensure,file,digest,ex,ROOT,np,ThreadPoolExecutor,threadpool_limits
from .rise import verify
K="omgisgithub/chinese-ai-cheaper"
REV="2f0f31abab2b0443995bc227b42f2e0902471f73"
ART=ex.RUN/"sol958.npz"
REPORT=ROOT/"reports/sol958.json"
MODEL="gpt-6.1-sol"

def final(events):
    if len(events)<2 or events[-1]["type"]!="idle" or events[-1]["data"].get("outcome")!="succeeded":return
    if events[-2]["type"]!="assistant":return
    msgs=[r["data"] for r in events if r["type"]=="assistant"]
    if any(a["model"].get("id")!=MODEL or a["model"].get("providerID")!="openai" for a in msgs):return
    last=msgs[-1]
    if last.get("finish")!="stop" or any(a.get("finish")=="stop" for a in msgs[:-1]):return
    rid=(last.get("native") or {}).get("responseId")
    parts=last["content"]
    if not rid or len(parts)!=1 or parts[0].get("type")!="text":return
    t=parts[0].get("text")
    if isinstance(t,str) and not work.pi.BAD.search(t):return rid,src.matched.clean(t)

def main():
    info=json.loads(work.get("https://api.github.com/repos/"+K+"/git/trees/"+REV+"?recursive=1",6000000))
    rows=[r for r in info["tree"] if r["path"].split("/")[-1].startswith("sol_") and r["path"].endswith(".session.json")]
    ensure(not info["truncated"] and info["sha"]==REV and 0<len(rows)<50 and sum(a["size"] for a in rows)<2000000,"bounds")
    def read(a):
        path=a["path"]
        ensure(a["mode"]=="100644" and re.fullmatch(r"runs/[\w/]+\.session\.json",path),"path")
        b=work.get("https://raw.githubusercontent.com/"+K+"/"+REV+"/"+path,a["size"])
        verify(b,a["sha"])
        return final(json.loads(b))
    skip=ag.team.protect()
    for m in (ag.team,q.d,q.n,q.p,q.prior,q):
        skip.update(ag.run.load(m.ART,m.REPORT)["ids"][:,5])
    ids=[]
    ts=[]
    with ThreadPoolExecutor(4) as pool:answers=list(pool.map(read,rows))
    counts=Counter(a[0] for a in answers if a)
    for r,a in zip(rows,answers):
        if not a or not a[1] or counts[a[0]]!=1:continue
        tok=ex.token(a[1])
        if not tok or tok in skip:continue
        skip.add(tok)
        ids.append(("eval",K,r["path"].split("/")[-1].split("_")[1],"message",MODEL,tok))
        ts.append(a[1])
    out=dict(source=K,rev=REV,pins=[r["sha"] for r in rows],retained=len(ts),groups=Counter(a[2] for a in ids))
    if ids:
        ag.persist(ART,x=src.features(ts),ids=np.asarray(ids))
        out["sha"]=digest(ART)
    ag.record(REPORT,out)
    print(len(rows),len(ids),out["groups"])
if __name__=="__main__":
    with threadpool_limits(1):work.guarded(main)
