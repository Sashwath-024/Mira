"""Evaluation-only extraction of linked visible replies, one session at a time."""
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
from . import locate953 as find, delta951
from .locate953 import ag,ensure,ROOT,work,np,file,digest,threadpool_limits,h,src
ex=ag.ex
REPORT=ROOT/"reports/project953.json"
ART=ex.RUN/"project953.npz"

def answer(parts,label):
    parts=sorted(parts,key=lambda r:r[0])
    if len(parts)>500 or any(b[0]!=a[0]+1 for a,b in zip(parts,parts[1:])):return
    text=[]
    roles=[]
    last=None
    for j,(i,d) in enumerate(parts):
        if not d or d.get("modelCall_error") or len(d.get("choices") or [])!=1:return
        c=d["choices"][0] or {}
        x=c.get("delta") or {}
        if any((c.get("message") or {}).values()) or x.get("tool_calls"):return
        if c.get("finish_reason")!=("stop" if j==len(parts)-1 else None):return
        if x.get("role"):roles.append(x["role"])
        raw=d.get("model")
        if raw not in ("unknown",None,"") and ag.model(raw)!=label:return
        if x.get("content"):
            last=ag.model(raw)
            text.append(x["content"])
    if set(roles)!={"assistant"} or parts[0][1]["choices"][0]["delta"].get("role")!="assistant":return
    if label not in (last,ag.model(parts[-1][1].get("model"))):return
    t="".join(text)
    if t and not work.pi.BAD.search(t):return src.matched.clean(t)

def read(r,labels):
    f=ag.reader(r)
    cols=[0,1,2,4,15,36,41,44,46,47,50,58,64,70,71,206,217]
    for i,suffix in [(0,"session.id"),(4,"data.id"),(15,"delta.content"),(36,"delta.role"),
                     (41,"tool_calls.list.element.id"),(46,"message.content"),(70,"data.model")]:
        ensure(f.schema.column(i).path.endswith(suffix),"nested field")
    ensure([f.schema.column(i).path.split(".")[-1] for i in cols]==
        "id entry_index parsed id content role id finish_reason content role id copilot_model_warning_message code model modelCall_error model resolved_model".split(),"schema")
    reject=set()
    groups=defaultdict(list)
    first=last=None
    for j in range(f.num_row_groups):
        for batch in f.reader.read_row_group(j,column_indices=cols,use_threads=False).to_batches(1024):
            for row in batch.to_pylist():
                sid=(row.get("session") or {}).get("id")
                if not sid:continue
                key=h("950/"+sid)
                first=first or key
                last=key
                label=labels.get(key)
                if not label:continue
                d=row.get("data") or {}
                props=(d.get("toolTelemetry") or {}).get("properties") or {}
                if d.get("copilot_model_warning_message") or d.get("copilot_warning_messages") or any(
                    v and v!="unknown" and ag.model(v)!=label for v in
                    (d.get("model"),props.get("model"),props.get("resolved_model"))):
                    reject.add(key)
                if d.get("id"):
                    groups[key,d["id"]].append((row["entry_index"],d if row["parsed"] else None))
    reject.update([first,last])
    out=[]
    for (key,rid),parts in groups.items():
        if key in reject:continue
        m=labels[key]
        t=answer(parts,m)
        if t:out.append((key,m,len(parts),t))
    return out

def main():
    labels=find.lookup()
    ensure(Counter(labels.values())==file(ag.META)["counts"],"lookup")
    tree=find.inventory()
    counts={i:sum(c.values()) for i,c,status in file(find.REPORT) if status=="ok"}
    available={i:sum(sum(c.values()) for _,c in groups) for i,groups,_ in file(find.loc.REPORT)}
    chosen=[]
    total=0
    for i in sorted(counts,key=lambda i:(-counts[i],-available[i],i)):
        a=tree[i]
        if len(chosen)>=12:break
        if total+a["size"]>1800000000 or a["size"]>=220000000:continue
        chosen.append(a)
        total+=a["size"]
    prior={p[1] for p in file(find.prev.REPORT)["pins"]}|set(file(delta951.REPORT)["pins"])
    ensure(not prior.intersection(r["lfs"]["oid"] for r in chosen),"shard overlap")
    print(len(chosen),total,flush=True)
    skip=ag.team.protect()
    sessions=set()
    for path in (ag.team.ART,delta951.ART,ex.RUN/"neon952.npz",find.prev.ART):
        if path==find.prev.ART and not path.exists():continue
        with np.load(path,allow_pickle=False) as a:
            skip.update(a["ids"][:,5])
            sessions.update(a["ids"][:,2])
    rows=[]
    ts=[]
    audit=Counter()
    with ThreadPoolExecutor(2) as pool:
        for i,entries in enumerate(pool.map(lambda r:read(r,labels),chosen)):
            n=0
            for key,m,count,text in sorted(entries,key=lambda r:h(r[0]+ex.token(r[-1]))):
                tok=ex.token(text)
                if key in sessions or tok in skip:
                    audit["overlap"]+=1
                    continue
                if m not in src.TARGETS:
                    if n>=120:
                        audit["capped"]+=1
                        continue
                    n+=1
                skip.add(tok)
                rows.append(("project",str(i),key,"single" if count==1 else "multi",m,tok))
                ts.append(text)
            print(i,len(rows),Counter(r[4] for r in rows if r[4] in src.TARGETS),flush=True)
    out=dict(pins=[r["lfs"]["oid"] for r in chosen],size=total,audit=audit,counts=Counter(r[4] for r in rows),
             sessions=len(set(r[2] for r in rows)),types=Counter(r[3] for r in rows))
    if ts:
        ag.persist(ART,x=src.features(ts),ids=np.asarray(rows))
        out["sha"]=digest(ART)
    ag.record(REPORT,out)

if __name__=="__main__":
    with threadpool_limits(1):work.guarded(main)
