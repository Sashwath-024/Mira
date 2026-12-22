"""Exploratory single stopped delta. Never concatenate streamed content."""
from . import project950 as p
from .project950 import (ag,team,run,net,ensure,ROOT,ex,work,np,features,file,digest,
                        threadpool_limits,h,src,Counter,ThreadPoolExecutor)
from collections import defaultdict
REPORT=ROOT/"reports/delta951.json"
ART=ex.RUN/"delta951.npz"

def evidence(raw):
    if raw is None or raw=="":return "missing"
    if raw=="unknown":return "unknown"
    return ag.model(raw) or "unsupported"

def scan(r,labels):
    f=ag.reader(r)
    cols=[0,1,2,4,15,36,41,44,46,47,50,58,64,70,71,206,217]
    ensure([f.schema.column(i).path.split(".")[-1] for i in cols]==
        "id entry_index parsed id content role id finish_reason content role id copilot_model_warning_message code model modelCall_error model resolved_model".split(),"schema")
    audit=Counter()
    conflicts=set()
    confirmed=set()
    seen=Counter()
    candidates=[]
    boundary=set()
    last=None
    for j in range(f.num_row_groups):
        batches=f.reader.read_row_group(j,column_indices=cols,use_threads=False).to_batches(1024)
        for batch in batches:
            for row in batch.to_pylist():
                sid=(row.get("session") or {}).get("id")
                if not sid:continue
                key=h("950/"+sid)
                if last is None:boundary.add(key)
                last=key
                m=labels.get(key)
                if not m:continue
                d=row.get("data") or {}
                group="known" if m in src.TARGETS else "older"
                if d.get("copilot_model_warning_message") or d.get("copilot_warning_messages"):
                    conflicts.add(key)
                props=(d.get("toolTelemetry") or {}).get("properties") or {}
                for name,val in (("raw",d.get("model")),("model",props.get("model")),("resolved",props.get("resolved_model"))):
                    if val and val!="unknown":
                        if ag.model(val)!=m:
                            conflicts.add(key)
                            audit["conflict/"+name+"/"+group]+=1
                        elif name=="resolved":confirmed.add(key)
                rid=d.get("id")
                if not rid:continue
                pair=key,rid
                seen[pair]+=1
                choices=d.get("choices") or []
                if len(choices)!=1 or not choices[0] or choices[0].get("finish_reason")!="stop":continue
                c=choices[0]
                delta=c.get("delta") or {}
                alt=c.get("message") or {}
                if not row["parsed"] or d.get("modelCall_error") or delta.get("role")!="assistant" or delta.get("tool_calls") or any(alt.values()):continue
                t=delta.get("content")
                if not isinstance(t,str) or not t:continue
                raw=evidence(d.get("model"))
                audit["stopped/"+m+"/"+("match" if raw==m else raw if raw in ("missing","unknown","unsupported") else "conflicting")]+=1
                if raw not in (m,"missing","unknown"):continue
                text=src.matched.clean(t) if not work.pi.BAD.search(t) else ""
                if not text:audit["filtered/"+group]+=1;continue
                candidates.append((pair,m,raw,text))
    boundary.add(last)
    accepted=[]
    for pair,m,raw,t in candidates:
        key=pair[0]
        if key in boundary or seen[pair]!=1:audit["partial"]+=1;continue
        if key in conflicts:audit["session_conflict"]+=1;continue
        tier="reply" if raw==m else ("resolved_session" if key in confirmed else "session_only")
        accepted.append((tier,key,m,t))
    return audit,accepted

def main():
    rows=[r for r in ag.tree() if r["path"].startswith("agent_session_logs/")]
    chosen=p.select(rows,file(p.locate950.REPORT))[:5]
    ensure(len(chosen)==5 and sum(r["size"] for r in chosen)<850000000,"budget")
    ensure(digest(ag.LABELS)==file(ag.META)["sha"],"index")
    with np.load(ag.LABELS,allow_pickle=False) as a:
        labels={k.decode():v.decode() for k,v in zip(a["keys"],a["labels"])}
    ensure(Counter(labels.values())==file(ag.META)["counts"],"lookup")
    seen=team.protect()
    for path in (team.ART,p.ART):
        if path.exists():
            with np.load(path,allow_pickle=False) as a:seen.update(a["ids"][:,5])
    audit=Counter()
    records=[]
    with ThreadPoolExecutor(2) as pool:
        for i,(counts,replies) in enumerate(pool.map(lambda r:scan(r,labels),chosen)):
            audit.update(counts)
            records.extend((tier,i,key,m,t) for tier,key,m,t in replies)
            print(i,len(records),flush=True)
    ids=[]
    ts=[]
    counts=Counter()
    for tier,i,key,m,t in sorted(records,key=lambda r:(["reply","resolved_session","session_only"].index(r[0]),h(r[2]+ex.token(r[4])))):
        token=ex.token(t)
        if token in seen:audit["overlap"]+=1;continue
        if m not in src.TARGETS:
            if counts[i,tier]>=100:audit["capped"]+=1;continue
            counts[i,tier]+=1
        ids.append(("project","agentlogs",key,tier,m,token))
        seen.add(token)
        ts.append(t)
    out=dict(audit=audit,pins=[r["lfs"]["oid"] for r in chosen],records=len(ids))
    if ids:
        ids=np.asarray(ids)
        x=features(ts)
        ag.persist(ART,x=x,ids=ids)
        out["sha"]=digest(ART)
        old=run.load(net.ART,net.META)
        new=run.load(run.ART,run.REPORT)
        params=dict(base=run.load(run.gate.ART,run.gate.REPORT),mixed=dict(w=new["gate_w"],b=new["gate_b"]))
        for tier in sorted(set(ids[:,3].tolist())):
            ix=ids[:,3]==tier
            a=ids[ix]
            print(tier,Counter(a[:,4].tolist()))
            if run.ev.known(a).any():
                out[tier]=run.evaluate(a,x[ix],old,new,params,file(run.REPORT)["cuts"],"project")
            else:
                out[tier]=dict(counts=Counter(a[:,4].tolist()))
                for k,cut in file(run.REPORT)["cuts"].items():
                    q=params["base" if k=="original" else k]
                    out[tier][k]=int(((net.scale(x[ix],old)@q["w"]+q["b"])>=cut).sum())
            out[tier]["sessions"]=len(set(a[:,2]))
    ag.record(REPORT,out)

if __name__=="__main__":
    net.torch.set_num_threads(1)
    with threadpool_limits(1):work.guarded(main)
