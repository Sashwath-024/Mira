"""Read only required fields of public, pinned agent sessions for evaluation."""
from . import agent950 as ag, locate950, fingerprint944 as net,transfer949 as run
from .agent950 import (team, ensure,ROOT,ex,work,np,features,file,digest,threadpool_limits,h,src,Counter)
from concurrent.futures import ThreadPoolExecutor
import subprocess

REPORT=ROOT/"reports/project950.json"
ART=ex.RUN/"project950.npz"
SCORES=ROOT/"reports/project950-scores.json"

def select(rows,locations):
    rank=[]
    for i,groups,status in locations:
        if i in {0,16,100,200,300,400,504}:continue
        ct=Counter()
        for j,c in groups:ct.update(c)
        n=sum(v for k,v in ct.items() if k.startswith("gpt-6"))
        if n:rank.append((-n,-sum(ct.values()),i))
    total=0
    chosen=[]
    for _,_,i in sorted(rank):
        if len(chosen)==16:break
        n=rows[i]["size"]
        if n+total<=2600000000 and n<220000000:
            chosen.append(rows[i])
            total+=n
    return chosen

def parse(r,label):
    if not label or not r.get("parsed"):return "unlinked",""
    d=r.get("data") or {}
    if ag.model(d.get("model"))!=label:return "no_matching_model",""
    choices=d.get("choices") or []
    if len(choices)!=1 or not choices[0] or choices[0].get("finish_reason")!="stop":return "not_stop",""
    m=choices[0].get("message") or {}
    if m.get("role")!="assistant" or m.get("tool_calls"):return "not_final_message",""
    t=m.get("content")
    if not isinstance(t,str) or not t or work.pi.BAD.search(t):return "filter",""
    t=src.matched.clean(t)
    if not t:return "filter",""
    return "accepted",t

def scan(r,labels):
    try:f=ag.reader(r)
    except (subprocess.SubprocessError,OSError):return Counter(unavailable=1),[]
    cols={0:"session.id",2:"parsed",44:"data.choices.list.element.finish_reason",
          46:"data.choices.list.element.message.content",47:"data.choices.list.element.message.role",
          50:"data.choices.list.element.message.tool_calls.list.element.id",70:"data.model"}
    ensure(all(f.schema.column(j).path==s for j,s in cols.items()),"schema")
    out=[]
    audit=Counter()
    used=set()
    for g in range(f.num_row_groups):
        for batch in f.reader.read_row_group(g,column_indices=list(cols),use_threads=False).to_batches(1024):
            for r in batch.to_pylist():
                sid=(r.get("session") or {}).get("id")
                if not sid:continue
                key=h("950/"+sid)
                label=labels.get(key)
                if not label:continue
                if key not in used:
                    used.add(key)
                    audit["sessions/"+label]+=1
                reason,t=parse(r,label)
                audit[reason+"/"+(label if label in src.TARGETS else "older")]+=1
                if t:out.append((key,label,t))
    return audit,out

def collect():
    ensure(digest(ag.LABELS)==file(ag.META)["sha"],"index")
    with np.load(ag.LABELS,allow_pickle=False) as a:
        labels={k.decode():v.decode() for k,v in zip(a["keys"],a["labels"])}
    ensure(Counter(labels.values())==file(ag.META)["counts"],"labels")
    items=select([r for r in ag.tree() if r["path"].startswith("agent_session_logs/")],file(locate950.REPORT))
    print(len(items),sum(i["size"] for i in items),flush=True)
    seen=team.protect()
    with np.load(team.ART,allow_pickle=False) as a:seen.update(a["ids"][:,5])
    ids=[]
    ts=[]
    audit=Counter()
    pins=[]
    with ThreadPoolExecutor(2) as pool:
        for i,(c,records) in enumerate(pool.map(lambda r:scan(r,labels),items)):
            audit.update(c)
            pins.append([items[i]["path"],items[i]["lfs"]["oid"],items[i]["size"],c["unavailable"]])
            n=0
            for key,m,t in sorted(records,key=lambda row:h(row[0]+ex.token(row[2]))):
                tok=ex.token(t)
                if tok in seen:audit["overlap"]+=1;continue
                if m not in src.TARGETS:
                    if n>=100:audit["capped"]+=1;continue
                    n+=1
                seen.add(tok)
                ids.append(("project","agentlogs",key,"matched",m,tok))
                ts.append(t)
            print(i,len(ids),Counter(r[4] for r in ids if r[4] in src.TARGETS),flush=True)
    meta=dict(pins=pins,audit=audit,labels=Counter(r[4] for r in ids),sessions=len(set(r[2] for r in ids)))
    if ts:
        ag.persist(ART,x=features(ts),ids=np.asarray(ids))
        meta["sha"]=digest(ART)
    ag.record(REPORT,meta)

def score():
    a=run.load(ART,REPORT)
    old=run.load(net.ART,net.META)
    new=run.load(run.ART,run.REPORT)
    base=run.load(run.gate.ART,run.gate.REPORT)
    params=dict(base=base,mixed=dict(w=new["gate_w"],b=new["gate_b"]))
    ids,x=a["ids"],a["x"]
    known=run.ev.known(ids)
    if known.any():
        out=run.evaluate(ids,x,old,new,params,file(run.REPORT)["cuts"],"project")
        for key,p in (("new",new),("old",old)):
            pred=net.predict(x,p)[0]["neural"].argmax(1)
            ok=pred==run.ev.targets(ids)
            out[key]["session_mean"]=float(np.mean([ok[ids[:,2]==k].mean() for k in np.unique(ids[known,2])]))
        out["sessions"]=len(set(ids[known,2]))
    else:
        out={"outside":len(ids)}
        for k,cut in file(run.REPORT)["cuts"].items():
            p=params["base" if k=="original" else k]
            out[k]=int(((net.scale(x,old)@p["w"]+p["b"])>=cut).sum())
    ag.record(SCORES,out)
    print(out.get("known",0),out["outside"])

def main():
    collect()
    if ART.exists():score()

if __name__=="__main__":
    net.torch.set_num_threads(1)
    with threadpool_limits(1):work.guarded(main)
