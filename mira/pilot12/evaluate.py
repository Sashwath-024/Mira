"""Shared scoring for fresh local draws and exposed external trials."""
import json,hashlib,re,math
from collections import Counter
import numpy as np
from threadpoolctl import threadpool_limits
from mira.pilot10.expand import EXTRA,check
from mira.pilot10.evaluate import model,scores,signflip,weight,SHARDS,SIX
from mira.pilot10.gallery import cosine,compare
from mira.pilot8.model import center
from mira.pilot11 import evaluate as previous
from .collect import (ROOT,OUT,ensure,design,bank,SOURCES,GRID,SEED,oss,qwen,google,STORE,
                      digest,direct,file,save,chat,key,CAP,path,valid)

MASK=re.compile(EXTRA.pattern+r"|\b(?:gemma|google|gemini|anthropic|claude)\w*\b",re.I)


def read():
    ensure(file(OUT/"lock.json")==design() and file(OUT/"bank.json")==bank(),"lock")
    files={n:digest(OUT/n) for n in ("lock.json","bank.json")}
    sessions={}
    counts={}
    x=np.full((32,4,15,3),"",object)
    cost=np.zeros(x.shape[:3],int)
    ensure(len({key(p,k,r) for r in range(3) for p in range(32) for k in range(4)})==384,"seed")
    check(SIX/SHARDS[1]["file"],SHARDS[1]["sha256"])
    for m,src in enumerate(SOURCES):
        f=direct(OUT/f"identity-{m}.json")
        a=file(f)
        ensure(a["source"]==src and a["template"] and a["build"]=="b13171-88405c1af","source")
        files[f.name]=digest(f)
        target=weight(m) if m<10 else {10:oss.PATH,11:qwen.PATH,14:google.PATH}.get(m,STORE/src["file"])
        check(target,src["sha256"])
        for r in range(3):
            for p in range(32):
                if m>=12 and (r<2 or p<8):
                    continue
                phase=int(p>=8)
                f=path(r,m,p)
                a=file(f)
                ensure((a["r"],a["m"],a["p"])==(r,m,p) and len(a["rows"])==4,"batch")
                ensure(sessions.setdefault(a["session"],(r,m,phase))==(r,m,phase),"process reuse")
                files[f.name]=digest(f)
                c=counts.setdefault(f"{src['label']}/{phase}/{r}",Counter())
                for k,v in enumerate(a["rows"]):
                    ok=valid(v,chat(p,k),key(p,k,r),.7,CAP)
                    x[p,k,m,r]=MASK.sub("[redacted]",v["text"]) if ok else ""
                    tokens=v["input"]+v["output"]
                    if r==2:
                        cost[p,k,m]=tokens
                    c.update(valid=int(ok),slots=1,tokens=tokens,masked=int(bool(MASK.search(v["text"]))))
                    c[v["stop"]]+=1
    ensure(len(files)==1241 and set(files)=={p.name for p in OUT.iterdir()},"membership")
    save(ROOT/"data/pilot12-index.json",files)
    return x,cost,dict(labels=[s["label"] for s in SOURCES],counts=counts,sessions=len(sessions),
        sha256=hashlib.sha256(json.dumps(files,sort_keys=True).encode()).hexdigest(),
        failed=[k for k,v in counts.items() if v["valid"]<.95*v["slots"]])


def utility(ref):
    t=ref.ravel()
    sim=cosine(t,1,5)
    ok=t!=""
    valid_pairs=np.triu(ok[:,None]&ok[None,:],1)
    ids=np.arange(len(t))//2
    same=ids[:,None]==ids[None,:]
    a,b=sim[valid_pairs&same],sim[valid_pairs&~same]
    return float(a.mean()-b.mean()) if a.size and b.size else -2.


def matrices(x,n,m):
    result=[]
    u=[]
    for panel in x:
        row=[]
        util=[]
        for q in panel:
            refs=q[:n,:2]
            util.append(utility(refs))
            a=compare(refs,q[:,2:].ravel(),dict(kind="generic",answer=None))
            vals=np.stack([scores(a,m),center(a["cosine"],a["ok"])],axis=-1)
            row.append(vals.reshape(len(q),-1,n,2))
        result.append(row)
        u.append(util)
    return np.array(result),np.array(u)


def summarize(z,good,cost,c,n,perm):
    # Sum in canonical slot order for exact agreement at the endpoint.
    values=z.sum(1)
    num=good.sum(1)
    mean=values[...,0]/num.clip(min=1)[...,None]
    top=np.sort(mean,axis=-1)
    peak=top[...,-1]
    gap=peak-top[...,-2]
    pos=np.take_along_axis(values,perm[...,None],axis=3).argmax(3,keepdims=True)
    pred=np.take_along_axis(perm[...,None],pos,axis=3).squeeze(3)
    pred=np.where(num[...,None]>0,pred,-1)[c:]
    y=np.arange(n)[None,:,None]
    hit=pred[:,:n,:,0]==y
    row=dict(correct=int(hit.sum()),total=hit.size,recall=hit.mean((0,2)).tolist(),panels=hit.sum((1,2)).tolist(),
        empty=int((num[c:]==0).sum()),cosine=int((pred[:,:n,:,1]==y).sum()),tokens=None if cost is None else float(cost[c:,:,:n].sum(1).mean()))
    decisions=dict(pred=pred[...,0].tolist())
    for k,v in (("peak",peak),("gap",peak+.5*gap)):
        cal=np.where(num[:c,:n]>0,v[:c,:n],-np.inf)
        cut=float(np.sort(cal,axis=None)[math.ceil(.1*cal.size)-1])
        ensure(np.isfinite(cut),"calibration")
        take=((v>=cut)&(num>0))[c:]
        known=take[:,:n]
        outside=take[:,n:]
        decisions[k]=take.tolist()
        row[k]=dict(cut=cut,cal=float((cal>=cut).mean()),accepted=int(known.sum()),coverage=float(known.mean()),
            correct=int((hit&known).sum()),selective=float(hit[known].mean()) if known.any() else None,
            by_source=known.mean((0,2)).tolist(),stress=outside.sum((0,2)).tolist(),
            stress_total=outside.size,fa=float(outside.mean()))
    a,b=row["peak"],row["gap"]
    row["rejection_screen"]=(a["fa"]-b["fa"]>=.1 and b["coverage"]>=.85 and abs(b["coverage"]-a["coverage"])<=.05
       and b["correct"]>=a["correct"]-.02*hit.size and all(j<=i for i,j in zip(a["stress"],b["stress"])))
    return row,decisions


def study(x,c,n,cost=None):
    z,u=matrices(x,n,model())
    good=x[:,:,:,2:]!=""
    width=x.shape[1]
    if cost is None:
        perm=np.random.default_rng(previous.SEED).random((len(x),1,x.shape[-1]-2,n)).argsort(-1)
    else:
        perm=np.broadcast_to(np.arange(n),(len(x),1,1,n))
    results={}
    decisions={}
    for k in sorted({1,2,3,4,width}):
        rows=results[str(k)]={}
        for mode in ("shuffled","ranked"):
            used=np.broadcast_to(np.arange(width)<k,u.shape) if mode=="shuffled" else (-u).argsort(1,kind="stable").argsort(1)<k
            rows[mode],decisions[f"{k}-{mode}"]=summarize(z*used[:,:,None,None,None,None],
                 good&used[:,:,None,None],None if cost is None else cost*used[:,:,None],c,n,perm)
            if cost is not None:
                rows[mode]["selection"]=used[c:].sum(0).tolist()
        ensure(k!=width or rows["shuffled"]==rows["ranked"],"endpoint")
    decisions["order"]=(-u).argsort(1,kind="stable").tolist()
    return results,decisions


def primary(r):
    a,b=[r["results"]["2"][k] for k in ("ranked","shuffled")]
    d=np.array(a["panels"])-b["panels"]
    ci=np.quantile(d[np.random.default_rng(SEED).integers(24,size=(10000,24))].mean(1)/12,[.025,.975])
    p=signflip(d)
    gates=dict(quality=not r["failed"],gain=d.sum()>=15,positive=ci[0]>0,significant=p<.05,
        protected=min(np.array(a["recall"])-b["recall"])>=-2/24-1e-12,cost=a["tokens"]<=1.10*b["tokens"])
    return dict(delta=float(d.sum()/288),interval=ci.tolist(),p=p,gates={k:bool(v) for k,v in gates.items()},passed=all(gates.values()))


def main(name):
    if name=="local":
        x,cost,r=read()
        args=x,8,12,cost
    else:
        ensure(name in ("ground","psych"),"study")
        x,c,r=previous.data(name)
        args=x.reshape(-1,8,*x.shape[1:]),c,9 if name=="ground" else 6
    with threadpool_limits(limits=1):
        rows,d=study(*args)
        ensure((rows,d)==study(*args),"replay")
    r["results"]=rows
    if name=="local":
        r["primary"]=primary(r)
        print(r["primary"])
    else:
        old=file(ROOT/f"reports/pilot11-{name}.json")
        for n,v in old["main"].items():
            ensure(v["verifier"]["correct"]==rows[n]["shuffled"]["correct"] and
                   v["stress_counts"]==rows[n]["shuffled"]["peak"]["stress"],"prior mismatch")
    f=ROOT/f"data/pilot12-{name}-decisions.json"
    save(f,d)
    r["decisions"]=digest(f)
    save(ROOT/f"reports/pilot12-{name}.json",r)
    print(name,[(n,a["ranked"]["correct"]) for n,a in rows.items()])


if __name__=="__main__":
    import sys
    main(sys.argv[1])
