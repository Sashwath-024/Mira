"""Independent statistical analogue of clipped source likelihood. Evaluation only."""
import json
import numpy as np
from scipy.special import softmax
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_limits
from .maa_source import FILES,source
from .data import ROOT,dataset,ensure,clean,norm,file,digest,save
from .evaluate import REPORT
from .reject import vec

FAMILIES=("gpt","claude","gemini","mistral","llama")
ROLES=("test-1","test-2","test-3")


def grid(name):
    rows={}
    models={}
    with source(name).open(encoding="utf8") as f:
        for line in f:
            ensure(len(line)<65536,"line length")
            row=json.loads(line)
            m,r=row["source"],row["role"]
            k=row["seed_id"],r,m
            ensure(row["split"]=="test" and m in FAMILIES and r in ROLES and k not in rows,"key")
            ensure(models.setdefault(m+"/"+r,row["model"])==row["model"],"model")
            rows[k]=clean(row["text"] or "")
    seeds=sorted({k[0] for k in rows})
    ensure(len(seeds)==FILES[name][2] and len(rows)==len(seeds)*15,"size")
    return [rows[k,r,m] for k in seeds for r in ROLES for m in FAMILIES],set(seeds),models


def grams(t):
    b=bytes(3)+t.encode("utf8")
    return np.ndarray((len(b)-3,),dtype=">u4",buffer=b,strides=(1,))


def counts(texts):
    a=np.concatenate([grams(t) for t in texts])
    ids,n=np.unique(a,return_counts=True)
    contexts=np.bincount(ids>>8,weights=n,minlength=1<<24).astype(np.int32)
    return np.append(ids,np.uint32(0xffffffff)),np.append(n,0),contexts


def evidence(banks,t):
    g=grams(t)
    if not len(g):
        return 0.,0.
    parts=[]
    seen=np.ones(len(g),bool)
    for ids,n,contexts in banks:
        loc=ids.searchsorted(g)
        total=contexts[g>>8]
        seen&=total>0
        parts.append(np.log((.1+n[loc]*(ids[loc]==g))/(25.6+total)))
    a=(parts[0]-parts[1])*seen
    return np.clip(a,-1,1).mean(),a.mean()


def fit():
    x,y,s,_,_=dataset()
    tr=x[s=="fit"].tolist()
    ensure(all(tr),"expected the original complete training grid")
    labels=y[s=="fit"]//2
    receipt=file(REPORT)
    p=ROOT/"runs"/receipt["run"]/"linear.npz"
    ensure(digest(p)==receipt["files"]["linear.npz"],"weights")
    with np.load(p,allow_pickle=False) as f:
        params=dict(f)
    binary=LogisticRegression(alpha=1.,max_iter=800,tol=1e-5).fit(vec(tr,params),labels)
    ensure(binary.n_iter_.max()<800,"convergence")
    banks=[counts([t for t,j in zip(tr,labels,strict=True) if j==i]) for i in range(2)]
    def score(texts):
        result=[]
        for start in range(0,len(texts),512):
            ts=texts[start:start+512]
            mat=vec(ts,params)
            p=softmax(mat@params["char_coef"].T+params["char_bias"],axis=1)
            result.append(np.column_stack([p[:,:2].sum(1)-p[:,2:].sum(1),
                -binary.decision_function(mat),np.array([evidence(banks,t) for t in ts])]))
        return dict(zip(("pooled","direct","clipped","raw"),np.vstack(result).T,strict=True))
    cuts={m:float(np.sort(abs(v))[int(np.ceil(.1*len(v)))-1]) for m,v in score(x[s=="cal"].tolist()).items()}
    return tr,score,cuts


def summarize(v,ok,cut):
    v=v.reshape(-1,3,5)
    take=(abs(v)>=cut)&ok
    hit=((v[:,:,:2]<0)==np.arange(2))&ok[:,:,:2]
    known=take[:,:,:2]
    return dict(accuracy=float(hit.mean()),per_role=hit.mean((0,2)).tolist(),
        recall=hit.mean((0,1)).tolist(),coverage=float(known.mean()),
        accepted=int(known.sum()),correct=int(hit.sum()),correct_accepted=int((hit&known).sum()),
        selective=float(hit[known].mean()) if known.any() else None,
        outside=dict(zip(FAMILIES[2:],take[:,:,2:].mean((0,1)).tolist()))),hit.mean((1,2))


def phrases(t):
    words=t.split()
    return (" ".join(words[i:i+12]) for i in range(len(words)-11))


def main():
    tr,score,cuts=fit()
    training=set(map(norm,tr))
    anchors={p for t in training for p in phrases(t)}
    a={"cuts":cuts}
    prev=set()
    docs=set()
    for name in FILES:
        ts,seeds,models=grid(name)
        ok=np.array(list(map(bool,ts))).reshape(-1,3,5)
        clean_text=list(map(norm,ts))
        distinct=set(clean_text)
        out=a[name]=dict(n=len(ts),invalid=int((~ok).sum()),models=models,
            train_exact=sum(t in training for t in clean_text),
            train_phrase=sum(any(p in anchors for p in phrases(t)) for t in clean_text),
            earlier_seeds=len(prev&seeds),earlier_text=len(docs&distinct))
        prev.update(seeds)
        docs.update(distinct)
        hits={}
        for m,v in score(ts).items():
            out[m],hits[m]=summarize(v,ok,cuts[m])
        delta=hits["clipped"]-hits["direct"]
        rng=np.random.default_rng(231210)
        boot=np.concatenate([rng.choice(delta,size=(200,len(delta))).mean(1) for _ in range(50)])
        out.update(delta=float(delta.mean()),interval=np.quantile(boot,[.025,.975]).tolist())
        print(name,out["delta"],out["interval"],flush=True)
    target=ROOT/"reports/maa.json"
    if target.exists():
        ensure(file(target)==a,"replay drift")
    else:
        save(target,a)


if __name__=="__main__":
    with threadpool_limits(limits=1):
        main()
