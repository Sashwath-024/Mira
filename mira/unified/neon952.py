"""Secondary diagnostic only. Message label present, terminal stop unavailable."""
from . import delta951 as delta
from .delta951 import (ag,team,run,net,ensure,ROOT,ex,work,np,features,file,digest,
                       threadpool_limits,src,Counter,ThreadPoolExecutor)
REPORT=ROOT/"reports/neon952.json"
ART=ex.RUN/"neon952.npz"

def project(rows):
    out=[]
    audit=Counter()
    for i,r in enumerate(rows):
        m=r.get("message") or {}
        if r.get("type")!="message" or m.get("role")!="assistant":continue
        label=work.release(m.get("model"))
        if not label or not label.startswith(("gemini-4-","gpt-6")) or label not in src.TARGETS:continue
        if any(m.get(k) for k in ("toolCalls","tool_calls","function_call","toolCall","stopReason","stop_reason","finish_reason","errorMessage")):continue
        if r.get("isSidechain") or r.get("isApiErrorMessage"):continue
        if any(v and work.release(v)!=label for v in (m.get("requestedModel"),r.get("requestedModel"))):continue
        if i+1<len(rows):
            following=rows[i+1]
            if following.get("type")!="message" or (following.get("message") or {}).get("role")!="user":continue
        t=work.visible(m.get("content"))
        text=src.matched.clean(t) if t and not work.pi.BAD.search(t) else ""
        if not text:audit["filtered"]+=1;continue
        out.append((label,text,"end" if i+1==len(rows) else "next_user"))
    return audit,out

def main():
    prior=file(ROOT/"reports/work935.json")["projects"]
    items=[r for r in work.select() if any(m.startswith(("gemini","gpt-")) for m in prior.get(r[0],{}))]
    ensure(len(items)==9 and sum(r[3] for r in items)<18000000,"inputs")
    seen=team.protect()
    for path in (team.ART,delta.ART):
        with np.load(path,allow_pickle=False) as a:seen.update(a["ids"][:,5])
    rows=[]
    ts=[]
    audit=Counter()
    with ThreadPoolExecutor(3) as pool:
        for r,(c,answers) in zip(items,pool.map(lambda r:work.download(r,project),items)):
            audit.update(c)
            for label,t,tier in answers:
                key=ex.token(t)
                if key in seen:audit["overlap"]+=1;continue
                seen.add(key)
                rows.append(("secondary",r[0],r[4],tier,label,key))
                ts.append(t)
    out=dict(audit=audit,pins=[r[:5] for r in items],rows=len(rows))
    if rows:
        ids=np.asarray(rows)
        x=features(ts)
        ag.persist(ART,x=x,ids=ids)
        old=run.load(net.ART,net.META)
        new=run.load(run.ART,run.REPORT)
        params=dict(base=run.load(run.gate.ART,run.gate.REPORT),mixed=dict(w=new["gate_w"],b=new["gate_b"]))
        out.update(sessions=len(set(ids[:,2])),sha=digest(ART),boundary=Counter(ids[:,3].tolist()))
        out["results"]=run.evaluate(ids,x,old,new,params,file(run.REPORT)["cuts"],"project")
        out["old_screen_hits"]=int(((run.net.predict(x,old)[0]["neural"].argmax(1)==run.ev.targets(ids))&
            (net.scale(x,old)@params["base"]["w"]+params["base"]["b"]>=file(run.REPORT)["cuts"]["original"])).sum())
    ag.record(REPORT,out)
    print(len(rows),audit,out.get("results",{}))

if __name__=="__main__":
    net.torch.set_num_threads(1)
    with threadpool_limits(1):work.guarded(main)
