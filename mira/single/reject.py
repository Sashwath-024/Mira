"""Character proximity at frozen coverage. No new training labels."""
from .additional import SOURCES
from .data import dataset,ROOT,file,save,BASE,clean,hashlib,ensure,LABELS,digest
from .models import VEC,normalize,softmax,np
from .evaluate import REPORT


def vec(t,p):
    a=VEC.transform(t)
    a.data=np.log(a.data)+1
    return normalize(a.multiply(p["idf"]))


def rates(t,y,p,centers,cuts=None):
    a=vec(t,p)
    prob=softmax(a@p["char_coef"].T+p["char_bias"],axis=1)
    pred=prob.argmax(1)
    sim=(a@centers.T)[np.arange(len(t)),pred].clip(min=0.)
    scores=np.stack([prob.max(1),np.sqrt(sim*prob.max(1))])
    if cuts is None:
        return np.sort(scores,axis=1)[:,int(np.ceil(.1*len(t)))-1]
    known=y<4
    report={}
    for name,v,threshold in zip(("confidence","proximity"),scores,cuts,strict=True):
        take=(v>=threshold)&(t!="")
        report[name]=dict(coverage=float(take[known].mean()),correct=float(((pred==y)&take)[known].mean()),
            selective=float((pred[known&take]==y[known&take]).mean()) if (known&take).any() else None,
            fa=float(take[~known].mean()),by_unknown=[float(take[y==m].mean()) for m in (4,5)] if (y==5).any() else [])
    return report


def main():
    r=file(REPORT)
    path=ROOT/"runs"/r["run"]/"linear.npz"
    ensure(digest(path)==r["files"]["linear.npz"],"model")
    with np.load(path,allow_pickle=False) as f:
        p=dict(f)
    x,y,s,_,_=dataset()
    centers=normalize(np.vstack([np.asarray(vec(x[(s=="fit")&(y==m)],p).mean(0)) for m in range(4)]))
    cuts=rates(x[s=="cal"],y[s=="cal"],p,centers)
    ensure(abs(cuts[0]-r["cuts"]["char"])<1e-8,"calibration")
    groups={}
    missing={}
    for line in SOURCES:
        name,_,h=line.split()
        source=file(BASE/(name+".json"))
        ensure(source["source"]==h,"pin")
        a=source["records"]
        if set(LABELS)-set(a):
            missing[name]=sorted(set(LABELS)-set(a))
            continue
        keys=set.intersection(*(set(a[k]) for k in LABELS))
        ordered=sorted(keys,key=lambda k:hashlib.sha256(("131441"+k).encode()).digest())[:250]
        t=np.array([clean(a[k][i]) for i in ordered for k in LABELS])
        groups[name]=dict(items=len(ordered),invalid=int((t=="").sum()),**rates(t,np.tile(np.arange(6),len(ordered)),p,centers,cuts))
    macro={m:{k:float(np.mean([v[m][k] for v in groups.values()])) for k in ("fa","coverage","correct")}
           for m in ("confidence","proximity")}
    versions=file(BASE/"external.json")["answers"]
    t=np.array([clean(t) for row in versions for t in row[1:]])
    a=vec(t,p)
    probs=softmax(a@p["char_coef"].T+p["char_bias"],axis=1)
    sim=(a@centers.T)[np.arange(len(t)),probs.argmax(1)].clip(min=0)
    stress=[float(((score>=cut)&(t!="")).mean()) for score,cut in zip((probs.max(1),np.sqrt(sim*probs.max(1))),cuts)]
    save(ROOT/"reports/single-rejection.json",dict(groups=groups,missing=missing,cuts=cuts.tolist(),macro=macro,external=stress))
    print(macro,missing,stress)


if __name__=="__main__":
    main()
