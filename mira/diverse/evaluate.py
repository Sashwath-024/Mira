"""Five-way forced and selective outcomes. Cluster inference by original problem."""
import sys
from .fusion import np,RESULT,folder,params,rows,file,save,digest,ensure,REPORT,FUSED
from .data import SEED,LABELS,ROOT


def summarize(hit,ok,y,pred,take):
    known=y<5
    keep=known&take
    return dict(known=int(known.sum()),correct=int(hit.sum()),accuracy=float(hit[known].mean()),
        accepted=int(keep.sum()),coverage=float(keep.sum()/known.sum()),correct_accepted=int((hit&keep).sum()),
        selective=float(hit[keep].mean()) if keep.any() else None,
        yield_known=float((hit&keep).sum()/known.sum()),
        outside={name:dict(n=int((y==j).sum()),accepted=int((take&(y==j)).sum()),rate=float(take[y==j].mean()))
                 for j,name in ((5,"qwen"),(6,"deepseek")) if (y==j).any()})


def groupscore(hit,groups,cases,y):
    # Mean within family and case first, then case within group.
    by={}
    for g,k,j,val in zip(groups,cases,y,hit,strict=True):
        if j<5:
            by.setdefault(g,{}).setdefault(k,{}).setdefault(j,[]).append(val)
    return np.array([np.mean([np.mean([np.mean(values) for values in case.values()])
                    for case in by[g].values()]) for g in sorted(by)])


def bootstrap(delta):
    rng=np.random.default_rng(SEED)
    z=rng.choice(delta,size=(10000,len(delta))).mean(1)
    return dict(n_groups=len(delta),gain=float(delta.mean()),interval=np.quantile(z,[.025,.975]).tolist())


def evaluate(name):
    run=folder(name)
    data=[r for r in rows() if r[0]!="train"]
    s,g,c,y,m=[np.array([r[i] for r in data]) for i in (0,3,4,5,6)]
    ok=np.array([bool(r[8]) for r in data])
    long=np.array([len(r[7].strip())>20 for r in data])
    archive=run/"decisions.npz"
    ensure(file(run/"decisions.json")==dict(sha=digest(archive),data=digest(REPORT)),"scores")
    with np.load(archive,allow_pickle=False) as f:
        p=dict(f)
    cuts=file(run/"stack.json")["cuts"]
    results={}
    for key in ("mer","sensus","julis","memory","alpaca","domain"):
        ids=s==key
        labels=y[ids]
        known=labels<5
        scores={}
        summary=results[key]=dict(attempts=int(ids.sum()),invalid=int((~ok[ids]).sum()),groups=len(set(g[ids])),methods={})
        hits={}
        for k,v in p.items():
            if k.endswith("absolute"):
                continue
            z=v[ids]
            pred=z.argmax(1)
            hit=(pred==labels)&ok[ids]
            hits[k]=hit
            take=ok[ids]&(z.max(1)>=cuts[k])
            b=summarize(hit,ok[ids],labels,pred,take)
            q=summary["methods"][k]=b
            b["recall"]={label:float(hit[labels==j].mean()) for j,label in enumerate(LABELS) if (labels==j).any()}
            b["balanced"]=float(np.mean(list(b["recall"].values())))
            scores[k]=groupscore(hit,g[ids],c[ids],labels)
            b["group_macro"]=float(scores[k].mean())
            if k in ("combined","prior"):
                field="prior_absolute" if k=="prior" else "absolute"
                both=take&(p[field][ids]>=cuts[field])
                b["both"]=summarize(hit,ok[ids],labels,pred,both)
                b["display"]=summarize(hit,ok[ids],labels,pred,both&long[ids])
                b["by_version"]={str(a):dict(n=int((known&(m[ids]==a)).sum()),hits=int(hit[m[ids]==a].sum()))
                    for a in np.unique(m[ids][known])}
                mat=np.zeros((7,6),int)
                np.add.at(mat,(labels,np.where(ok[ids],pred,5)),1)
                b["matrix"]=mat.tolist()
        if key=="sensus":
            ensure(summary["groups"]==343 and len(set(c[ids]))==884,"primary")
            summary["paired"]=bootstrap(scores["combined"]-scores["prior"])
        if key=="mer":
            ensure(summary["methods"]["prior"]["correct"]==61 and summary["groups"]==93,"original")
            delta=hits["combined"].astype(float)-hits["prior"]
            summary["paired"]=bootstrap(np.array([delta[g[ids]==k].mean() for k in sorted(set(g[ids]))]))
        print(key,[round(summary["methods"][k]["accuracy"],4) for k in ("prior","mixed","combined")],summary.get("paired"))
    primary=results["sensus"]["paired"]
    def measures(k):
        return results[k]["methods"]["combined"]
    passed=bool(primary["gain"]>.05 and primary["interval"][0]>0 and measures("mer")["correct"]>61
        and measures("domain")["accuracy"]>=results["domain"]["methods"]["prior"]["accuracy"]-.03
        and all(measures(k)["coverage"]>=.85 and all(z["rate"]<=.10 for z in measures(k)["outside"].values())
                for k in ("sensus","julis","memory","alpaca")))
    report=dict(run=name,numeric_gate=passed,training=file(run/"trained.json"),cuts=cuts,
        fusion=dict(zip(FUSED,params(run,"stack")["w"].tolist())),groups=results,
        linear={k:file(run/(k+".json")) for k in ("mixed","word","complete","shape")},
        hashes={k:digest(run/k) for k in ("stack.npz","decisions.npz","epoch3.safetensors","prior.npy","updated.npy")})
    if RESULT.exists():
        ensure(file(RESULT)==report,"score drift")
    else:
        save(RESULT,report)


if __name__=="__main__":
    evaluate(sys.argv[1])
