"""Test the weekly fit on linked times and the earlier failed task."""
from . import weekly as w,matched as m
from .weekly import (np,ex,hf,ROOT,file,save,ensure,json,digest,Counter,defaultdict,re,
                     threadpool_limits,panels,work,TARGETS,IDS)
REPORT=ROOT/"reports/check940.json"

def align(a):
    groups=defaultdict(list)
    for i,((sid,tick),t,y,s) in enumerate(a):groups[((t+450)//900,tick)].append(i)
    return [j for g in groups.values() if len(g)==3 and len({a[j][2] for j in g})==3 and
            max(a[j][1] for j in g)-min(a[j][1] for j in g)<=300 for j in g]

def weekly(par):
    train,_,_,_=panels()
    seen={ex.token(r.text) for a in train.values() for r in a}
    a=w.week(1,seen)[0]
    w.week(2,seen)
    c=w.week(3,seen)[0]
    ix=align(c)
    medians=np.array([np.median([len(r[3]) for r in a if r[2]==j]) for j in range(3)])
    y=np.array([r[2] for r in c])
    ts=[r[3] for r in c]
    out=dict(triples=len(ix)//3,medians=medians.tolist())
    for k,t in [("length",ts),("original",ts),("prefix",[s[:200] for s in ts]),
                ("letters",[re.sub("[^a-z ]"," ",s.lower()) for s in ts])]:
        if k=="length":pred=np.abs(np.array(list(map(len,t)))[:,None]-medians).argmin(1)
        else:pred=w.apply(par,t,"class").argmax(1)
        out[k]=[int((pred==y).sum()),int((pred[ix]==y[ix]).sum())]
    print(out,flush=True)
    return out

def external_rows():
    audit=file(m.REPORT.with_name("matched938b.json"))
    valid={(r["task"],r["expected"]):r for r in audit["rows"] if r["status"]=="valid"}
    items=[]
    for r in hf("/"+m.SOURCE+"/tree/"+m.REV+"?recursive=true"):
        if not r["path"].endswith(".jsonl"):continue
        task,client,label=r["path"].split("/")
        name=("claude-" if client=="claude-code" else "")+label[:-6]
        if any(t==task and m.norm(k)==name for t,k in valid):
            items.append((r["path"],r["size"],r.get("lfs",r)["oid"]))
    ensure(len(items)==len(valid)==23 and sum(r[1] for r in items)<730000000,"budget")
    with m.ThreadPoolExecutor(2) as pool:rows=list(pool.map(lambda a:m.parse(a,True),items))
    ensure(all(r[3]=="valid" for r in rows),"parse")
    return rows,valid

def external(par):
    rows,valid=external_rows()
    ts=[r[4] for r in rows]
    z=m.predict(ts)["original"]
    methods,gate=w.variants(par,ts,z)
    cut=file(m.refit.REPORT)["pi"]["original"]["entropy"]["cut"]
    out={}
    for k,v in (dict(original=z)|methods).items():
        ok=np.array([TARGETS[j]==r[2] for j,r in zip(v.argmax(1),rows)])
        known=np.array([r[2] in TARGETS for r in rows])
        keep=m.xlogy(v,v).sum(1)>=cut
        if k=="original":
            ensure(all(bool(b)==valid[t,label]["original"]["correct"] for b,(t,_,label,_,_) in zip(ok,rows)),"scores")
        out[k]=dict(correct=int(ok.sum()),accepted=int((known&keep).sum()),
                    hits=int((ok&keep).sum()),false_accepts=int((~known&keep).sum()))
    out["gate_active"]=int((gate>=.5).sum())
    print(out)
    return out

def main():
    ensure(digest(w.ART)==file(w.REPORT)["sha"],"artifact")
    with np.load(w.ART,allow_pickle=False) as src:par=dict(src)
    result=dict(weekly=weekly(par),external=external(par))
    if REPORT.exists():ensure(file(REPORT)==result,"replay")
    else:save(REPORT,result)
if __name__=="__main__":
    with threadpool_limits(1):work.guarded(main)
