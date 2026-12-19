"""External replay. No provider calls, model fitting or product enrollment."""
import hashlib,json,random,re,math
from collections import Counter
import numpy as np
from threadpoolctl import threadpool_limits
from mira.pilot10.gallery import compare
from mira.pilot10.evaluate import scores,model,signflip,ROOT,file,save,digest,direct,ensure
from mira.pilot8.model import center
from mira.pilot6.stats import selective
from .intake import OUT,GROUND,PINS

SEED=110311
NAMES=re.compile(r"\b(?:openai|chatgpt|gpt|claude|anthropic|sonnet|opus|google|gemini|deepseek|meta|llama|gemma|kimi|moonshot|openrouter|luna|terra|astra)(?:[- .]?\d+(?:\.\d+)*)?\b",re.I)
HIDDEN=re.compile(r"<\||\|>|</?(?:think|analysis|reasoning)>",re.I)


def data(name):
    src=direct(OUT/(name+".json"))
    receipt=file(ROOT/"reports"/f"pilot11-{name}-source.json")
    ensure(receipt["sha256"]==digest(src),"source changed")
    labels,runs,size,cn,tn,offset=(GROUND,10,293,72,216,1) if name=="ground" else (list(PINS),5,221,48,168,0)
    ensure(receipt["labels"]==labels,"labels")
    rows=file(src)["records"]
    keys=sorted(set(row[1] for row in rows))
    ensure(len(keys)==size and len(rows)==size*len(labels)*runs,"grid")
    random.Random(SEED).shuffle(keys)
    idx={k:i for i,k in enumerate(keys)}
    x=np.full((size,len(labels),runs),None,dtype=object)
    counts={s:Counter() for s in labels}
    for m,h,r,t,stop in rows:
        j=r-offset
        ensure(0<=m<len(labels) and 0<=j<runs and x[idx[h],m,j] is None,"duplicate")
        ensure(isinstance(t,str) and len(t)<=8192,"schema")
        ok=bool(t.strip()) and stop in ("stop","ok") and not HIDDEN.search(t)
        x[idx[h],m,j]=NAMES.sub("[redacted]",t) if ok else ""
        counts[labels[m]].update(valid=int(ok),masked=int(bool(NAMES.search(t))),slots=1)
    ensure(all(isinstance(v,str) for v in x.flat),"missing")
    for i,label in enumerate(labels):
        a=x[:,i,:]
        counts[label].update(repeated_items=sum(len(set(y))<len(y) for row in a if (y:=[v for v in row if v])),
            query_equals_ref=sum(v in row[:2] and bool(v) for row in a for v in row[2:]))
    cal=set(x[:cn].flat)-{""}
    test=set(x[cn:cn+tn].flat)-{""}
    return x[:cn+tn],cn//8,dict(counts=counts,shared_strings=len(cal&test),labels=labels,
        quality=all(c["valid"]>=.95*c["slots"] for c in counts.values()),sha256=receipt["sha256"],
        calibration_keys=cn,assessment_keys=tn,unused=size-cn-tn)


def vectorize(x,m,n):
    # queries and references ordered by item, then reported group, then run.
    items=[]
    for block in x:
        a=compare(block[:n,:2],block[:,2:].ravel(),dict(kind="generic",answer=None))
        items.append(np.stack([scores(a,m),center(a["cosine"],a["ok"])],-1))
    shape=(len(x)//8,8,x.shape[1],x.shape[2]-2)
    z=np.stack(items).reshape(*shape,n,2).transpose(0,2,3,1,4,5)
    good=(x[:,:,2:]!="").reshape(shape).transpose(0,2,3,1)
    return z,good


def decide(z,good,panels,n,k):
    v=z[:,:,:,:k].sum(3)
    num=good[:,:,:,:k].sum(3)
    # One candidate permutation per panel and repeat, common to all true labels.
    perm=np.random.default_rng(SEED).random((len(v),1,v.shape[2],n)).argsort(-1)
    ordered=np.take_along_axis(v,perm[...,None],axis=3)
    best=np.take_along_axis(perm[...,None],ordered.argmax(3,keepdims=True),axis=3).squeeze(3)
    pred=np.where(num[...,None]>0,best,-1)
    raw=v[...,0].max(-1)/num.clip(min=1)
    cal=np.where(num[:panels,:n]>0,raw[:panels,:n],-np.inf)
    cut=float(np.sort(cal,axis=None)[math.ceil(.1*cal.size)-1])
    ensure(np.isfinite(cut),"calibration coverage")
    take=((raw>=cut)&(num>0))[panels:]
    pred=pred[panels:]
    known=take[:,:n]
    y=np.arange(n)[None,:,None]
    ans=dict(calibration=float((cal>=cut).mean()),coverage=float(known.mean()),
             stress=take[:,n:].mean((0,2)).tolist(),stress_counts=take[:,n:].sum((0,2)).tolist(),
             empty=int((num[panels:]==0).sum()),ties=int(((v[panels:,:n,...,0]==v[panels:,:n,...,0].max(-1,keepdims=True)).sum(-1)>1).sum()))
    for i,label in enumerate(("verifier","cosine")):
        p=pred[:,:n,:,i]
        hit=p==y
        family=p//(n//3)==y//(n//3)
        ans[label]=dict(correct=int(hit.sum()),total=hit.size,accuracy=float(hit.mean()),family=float(family.mean()),
            by_family=family.reshape(len(hit),3,n//3,-1).mean((0,2,3)).tolist(),
            recall=hit.mean((0,2)).tolist(),by_run=hit.mean((0,1)).tolist(),panels=hit.sum((1,2)).tolist(),
            confusion=np.eye(n+1,dtype=int)[p].sum((0,2)).tolist())
        if i==0:
            ans["selective"]=selective(hit.transpose(0,2,1).reshape(-1,n),known.transpose(0,2,1).reshape(-1,n))
    return ans,pred,take


def run(name):
    x,panels,r=data(name)
    n=9 if name=="ground" else 6
    m=model()
    decisions={}
    for variant in ("main","normalized","swap"):
        if variant=="normalized":
            a=np.vectorize(lambda t:" ".join(re.findall(r"\w+",t.casefold())),otypes=[object])(x)
        elif variant=="swap":
            a=x[:,: ,[-2,-1,0,1]]
        else:
            a=x
        z,good=vectorize(a,m,n)
        r[variant]={}
        for k in ((1,2,4,8) if variant=="main" else (4,)):
            row,pred,take=decide(z,good,panels,n,k)
            r[variant][str(k)]=row
            decisions[variant+str(k)]=dict(pred=pred.tolist(),take=take.tolist())
    row=r["main"]["4"]
    d=np.array(row["verifier"]["panels"])-row["cosine"]["panels"]
    denom=n*(x.shape[2]-2)
    bootstrap=d[np.random.default_rng(SEED).integers(len(d),size=(10000,len(d)))].mean(1)/denom
    r["paired"]=dict(delta=float(d.mean()/denom),interval=np.quantile(bootstrap,[.025,.975]).tolist(),
        p=signflip(d) if name=="ground" else None)
    return r,decisions


if __name__=="__main__":
    import sys
    for name in sys.argv[1:] or ["ground","psych"]:
        ensure(name in ("ground","psych"),"name")
        with threadpool_limits(limits=1):
            r,d=run(name)
            ensure((r,d)==run(name),"replay drift")
        path=OUT/f"{name}-decisions.json"
        save(path,d)
        r["decisions"]=digest(path)
        save(ROOT/"reports"/f"pilot11-{name}.json",r)
        print(name,r["paired"],flush=True)
