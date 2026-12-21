"""Second development comparison. Fixed known retention, no operating threshold."""
from scipy.special import logit
from .expand import outside_grid,fetch,ThreadPoolExecutor,DEST,NEW,h,json,re,direct
from .outside import TASKS,gate,matched,panels,ex,screen,OUT,np,ROOT,file,save,ensure,threadpool_limits
RESERVED=("thinkingmachines/Inkling-Small:deepinfra","command-a-plus-05-2026","ministral-3b-2512","meta/muse-wonder")
TASK=list(TASKS)[:5]
RESULT=ROOT/"reports/transfer-background.json"

def download():
    items=[*outside_grid("2026-10-24",NEW,TASK),*outside_grid("2026-10-24",RESERVED[1:],ex.HOLD),
           *outside_grid("2026-09-17",RESERVED[:1],ex.HOLD)]
    print(len(items),flush=True)
    ensure(len(items)==418 and len({tuple(a[:3]) for a in items})==418,"alignment")
    ensure(all(0<r[4]<1000000 and re.fullmatch("[a-f0-9]{40}",r[-1]) and ".." not in r[3] for r in items),"scope")
    todo=[r for r in items if not direct(DEST/(r[-1]+".json")).exists()]
    with ThreadPoolExecutor(4) as pool:
        for i,_ in enumerate(pool.map(fetch,[todo[i:i+12] for i in range(0,len(todo),12)])):
            if i%10==0:print(i*12,flush=True)
    data=[file(DEST/(r[-1]+".json")) for r in items]
    ensure(all(a[:3]==b[:3] for a,b in zip(items,data)),"rows")
    save(DEST/"more.json",data)
    save(ROOT/"reports/transfer-more.json",dict(grid=h(json.dumps(items)),projection=h(json.dumps(data))))

def main():
    train,test,extra,_=panels()
    data=file(DEST/"more.json")
    ensure(h(json.dumps(data))==file(ROOT/"reports/transfer-more.json")["projection"],"projection")
    for t,k,m,s in data:
        r=ex.Row(t,k,t,m,ex.canonical(s))
        if t in TASK:extra[t].append(r)
        else:test[t].append(r)
    b=sum([test[t] for t in ex.HOLD],[])
    protected={ex.token(r.text) for r in b if r.text}
    a=[r for r in train["rise"]+sum([extra[k] for k in TASK],[]) if r.source in TASK and r.text and ex.token(r.text) not in protected]
    ts=[r.text for r in b]
    z=gate(a,ts,OUT+NEW)
    old,_=screen.restore()
    pars=screen.load(file(screen.REPORT))
    params=screen.reload(file(screen.RESULT))
    batches=[screen.extract(old,pars,ts[i:i+96]) for i in range(0,len(ts),96)]
    d,p,s,*_=[np.concatenate(l) for l in zip(*batches)]
    base=logit(np.clip(screen.membership(d,s,params),1e-8,1-1e-8))
    result=dict(fit=len(a),tests={})
    y=np.array([r.y for r in b])
    for t in ex.HOLD:
        task=np.array([r.source==t for r in b])
        known=task&(y<3)
        valid=task&np.array(list(map(bool,ts)))
        groups={m:task&np.array([r.model==m for r in b]) for m in {r.model for r in b}}
        groups.update(known=known,reserved=task&~known)
        result["tests"][t]={}
        for name,v in [("screen",base),("specialist",z),("combined",z+base)]:
            keep=matched(v,valid,known,int(.6*(known&valid).sum()))
            stats={m:[int(g.sum()),int((valid&g).sum()),int((keep&g).sum()),int((keep&g&(p==y)).sum())] for m,g in groups.items()}
            result["tests"][t][name]=stats
            print(t,name,stats["known"],stats["reserved"])
    if RESULT.exists():ensure(result==file(RESULT),"replay")
    else:save(RESULT,result)

if __name__=="__main__":
    import sys
    with threadpool_limits(1):
        if "--download" in sys.argv:download()
        else:main()
