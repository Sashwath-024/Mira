"""Fit a validation-only combiner. Compare all locked approaches on identical rows."""
import sys,re
import numpy as np
from scipy.special import softmax
from threadpoolctl import threadpool_limits
from sklearn.preprocessing import StandardScaler
from .features import predict,fit_lr
from .data import ROOT,rows,REPORT,ensure,file,save,digest,LABELS
from mira.storage import direct
from .probes import policy

RESULT=ROOT/"reports/atlas.json"
COMBINE=("clipped","raw","full","shape")


def center(v):
    return v-v.mean(1,keepdims=True)


def fuse(v):
    return np.column_stack([center(v[m]) for m in COMBINE])


def fit(v,y,ids):
    sc=StandardScaler()
    z=sc.fit_transform(fuse(v)[ids])
    w,b=fit_lr(z,y[ids])
    return dict(mu=sc.mean_,sd=sc.scale_,w=w,b=b,
        **{m:np.array(center(v[m][ids]).std()) for m in ("clipped","raw")})


def probabilities(p,v):
    z=(fuse(v)-p["mu"])/p["sd"]
    out={m:softmax(center(x)/p.get(m,1.),axis=1) for m,x in v.items()}
    out["fusion"]=softmax(z@p["w"].T+p["b"],axis=1)
    ensure(all(np.isfinite(x).all() for x in out.values()),"finite")
    return out


def threshold(a):
    return float(np.sort(a)[int(np.ceil(.1*len(a)))-1])


def outcome(y,hit,take):
    known=y<5
    return dict(accepted=int(take[known].sum()),coverage=float(take[known].mean()),
        correct_accepted=int((take&hit).sum()),per_attempt=float((take&hit)[known].mean()),
        selective=float(hit[known&take].mean()) if (known&take).any() else None,
        outside={name:dict(count=int((y==j).sum()),accepted=int(take[y==j].sum()),
                 rate=float(take[y==j].mean())) for j,name in ((5,"Qwen"),(6,"Grok")) if (y==j).any()})


def metrics(p,y,d,ok,cut,absolute):
    known=y<5
    pred=p.argmax(1)
    hit=(pred==y)&ok
    take=(p.max(1)>=cut)&ok
    recall={name:float(hit[y==j].mean()) for j,name in enumerate(LABELS) if (y==j).any()}
    domains={str(a):float(hit[known&(d==a)].mean()) for a in np.unique(d)}
    conf=np.zeros((5,6),int)
    np.add.at(conf,(y[known],np.where(ok,pred,5)[known]),1)
    return dict(n=int(known.sum()),correct=int(hit.sum()),accuracy=float(hit[known].mean()),
        confusion=conf.tolist(),recall=recall,weakest=min(recall.values()),by_domain=domains,
        macro_domain=float(np.mean(list(domains.values()))),confidence=outcome(y,hit,take),
        absolute=outcome(y,hit,absolute&ok),both=outcome(y,hit,absolute&take))


def compare(prob,y,d,seed,ok):
    diff=((prob["fusion"].argmax(1)==y)&ok).astype(int)-((prob["full"].argmax(1)==y)&ok).astype(int)
    rng=np.random.default_rng(64103)
    boot=np.zeros(10000)
    delta=[]
    for a in sorted(set(d)):
        mask=d==a
        ensure(np.array_equal(y[mask],np.tile(np.arange(5),150)),"balance")
        keys=seed[mask].reshape(-1,5)
        ensure(len(set(keys[:,0]))==150 and (keys==keys[:,:1]).all(),"seeds")
        t=diff[mask].reshape(150,5).mean(1)
        boot+=rng.choice(t,size=(10000,150)).mean(1)/2
        delta.append(float(t.mean()))
    return dict(delta=float(np.mean(delta)),interval=np.quantile(boot,[.025,.975]).tolist(),domains=delta)


def read_params(run):
    ensure(digest(run/"features.npz")==file(run/"features.json")["sha"],"features")
    with np.load(run/"features.npz",allow_pickle=False) as f:
        return dict(f)


def main(name):
    ensure(re.fullmatch("atlas-[0-9]+",name),"run")
    run=direct(ROOT/"runs"/name)
    meta=file(run/"trained.json")
    ensure(digest(run/"epoch3.safetensors")==meta["epochs"][-1]["sha"],"checkpoint")
    checks=file(run/"neural.json")
    ensure(meta["data"]==digest(REPORT) and checks["trained"]==digest(run/"trained.json")
        and checks["sha"]==digest(run/"neural.npy"),"neural")
    data=[r for r in rows() if r[0]!="train"]
    s,d,seed,y,ok=[np.array([r[j] if j!=6 else bool(r[j]) for r in data]) for j in (0,1,2,4,6)]
    v=predict(read_params(run),[r[5] for r in data],[r[7] for r in data])
    v["clipped"],v["raw"]=np.load(run/"neural.npy",allow_pickle=False).astype(float)
    params=fit(v,y,s=="fusion")
    p=probabilities(params,v)
    cal=s=="cal"
    cuts={m:threshold(z[cal].max(1)) for m,z in p.items()}
    raw=v["raw"].max(1)
    cutoff=threshold(raw[cal])
    stats={}
    for group in ("test","domain","version","joint","stress"):
        a=s==group
        stats[group]={m:metrics(z[a],y[a],d[a],ok[a],cuts[m],raw[a]>=cutoff) for m,z in p.items()}
    visible=np.array([len(r[5].strip())>20 for r in data])
    a=s=="stress"
    display=metrics(p["fusion"][a],y[a],d[a],ok[a]&visible[a],cuts["fusion"],raw[a]>=cutoff)["both"]
    a=s=="domain"
    primary=compare({m:z[a] for m,z in p.items()},y[a],d[a],seed[a],ok[a])
    f=stats["domain"]["fusion"]["confidence"]
    outside=stats["stress"]["fusion"]["confidence"]["outside"]
    primary["numeric_gate"]=bool(primary["delta"]>.05 and primary["interval"][0]>0 and
        f["coverage"]>=.85 and all(r["rate"]<=.10 for r in outside.values()))
    path=run/"fusion.npz"
    if not path.exists():
        np.savez_compressed(path,**params)
    with np.load(path,allow_pickle=False) as q:
        for m,z in probabilities(dict(q),v).items():
            np.testing.assert_array_equal(p[m],z)
    out=dict(run=name,training=meta,primary=primary,cuts=cuts,absolute=cutoff,groups=stats,
             stress_display=display,
             prompts=policy(v["full"],s,d,y),
             hashes={k:digest(run/k) for k in ("fusion.npz","features.npz","neural.npy","epoch3.safetensors")})
    if RESULT.exists():
        ensure(file(RESULT)==out,"score drift")
    else:
        save(RESULT,out)
    print(primary)


if __name__=="__main__":
    with threadpool_limits(limits=1):
        main(sys.argv[1])
