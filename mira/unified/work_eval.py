"""Frozen 20-way prediction on public reproduction projects."""
from .work import collect,guarded,Counter,defaultdict,re,ROOT,INDEX,digest,ensure,save,file
from .visible import scores,softmax
from .transfer import ex,model,panels,TARGETS,threadpool_limits,np
REPORT=ROOT/"reports/work935.json"

def groups(names):
    labels={k:k for k in names}
    buckets=defaultdict(set)
    for k in labels:
        buckets[k.split("/")[0].lower()].add(k)
        for left,right in re.findall(r"(\d{4})[._-](\d{5})",k):buckets[left+right].add(k)
    for b in buckets.values():
        alias={labels[k] for k in b}
        for k in labels:
            if labels[k] in alias:labels[k]=min(alias)
    return np.array([labels[k] for k in names])

def specialize(ts,y,group,base,eligible):
    z=base.copy()
    for g in sorted(set(group)):
        train=(group!=g)&np.isin(y,eligible)
        test=group==g
        a=[]
        for kind in ("word","char"):
            vec=ex.features(kind)
            x=vec.fit_transform(ts[train])
            v=vec.transform(ts[test])
            centers=np.vstack([np.asarray(x[y[train]==j].mean(axis=0)) for j in eligible])
            a.append(v@(centers/np.maximum(1e-12,np.linalg.norm(centers,axis=1,keepdims=True))).T)
        ix=np.ix_(test,eligible)
        z[ix]=.5*z[ix]+.5*z[ix].sum(1,keepdims=True)*softmax(10*np.mean(a,axis=0),axis=1)
    ensure(np.allclose(z.sum(1),1),"mass")
    return z

def summary(z,y,repo,group):
    r=scores(z,y,repo)
    if not r["known"]:return r
    r["repositories"]=r.pop("sessions")
    r["repository_mean"]=r.pop("session_mean")
    hit=z.argmax(1)==y
    per=np.array([hit[(group==g)&(y>=0)].mean() for g in sorted(set(group[y>=0]))])
    r["group_mean"]=float(per.mean())
    r["groups"]=len(per)
    if len(per)>1:r["group_interval"]=np.quantile(np.random.default_rng(935).choice(per,(5000,len(per))).mean(1),[.025,.975]).tolist()
    r["by"]={TARGETS[j]:int(hit[y==j].sum()) for j in np.unique(y[y>=0])}
    return r

def main():
    train,_,_,counts=panels()
    a,audit=collect(train)
    repo,keys,kind,names,ts=map(np.asarray,zip(*a))
    y=np.array([TARGETS.index(n) if n in TARGETS else -1 for n in names])
    group=groups(repo)
    support={m:len(set(group[names==m])) for m in set(names)}
    print(Counter(names),support,audit,flush=True)
    eligible=[j for j,m in enumerate(TARGETS) if support.get(m,0)>=4]
    base,expanded=[softmax(net.scores(ts.tolist())["mean"],axis=1) for net in (ex.Unified(),model(train,counts))]
    methods=dict(original=base,expanded=expanded,mean=(base+expanded)/2)
    if len(eligible)>=3:methods["specialist"]=specialize(ts,y,group,base,eligible)
    out=dict(manifest=digest(INDEX),labels=Counter(names),support=support,audit=audit,
         projects={p:Counter(names[repo==p]) for p in set(repo)},files=len(set(keys)),
         channels={k:Counter(names[kind==k]) for k in set(kind)})
    for label,ix in [("all",y>=-1),("explicit",kind!="unspecified"),("unspecified",kind=="unspecified")]:
        if ix.any():out[label]={k:summary(z[ix],y[ix],repo[ix],group[ix]) for k,z in methods.items()}
    print(out["all"]["original"])
    if REPORT.exists():ensure(file(REPORT)==out,"replay")
    else:save(REPORT,out)

if __name__=="__main__":
    with threadpool_limits(1):guarded(main)
