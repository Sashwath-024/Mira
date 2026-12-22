"""Frozen single-response development comparisons. No ranking by source."""
from collections import Counter
from sklearn.metrics import roc_auc_score
from . import intake944 as src, benchmark944 as bench, fingerprint944 as net
from .fingerprint944 import np, GROUP, TARGETS, softmax, v, file, digest, ensure, save, threadpool_limits
from .transfer import h, panels, ex
from . import validate944

def known(ids):
    return np.isin(ids[:,4],TARGETS)

def targets(ids):
    return np.array([TARGETS.index(m) if m in TARGETS else -1 for m in ids[:,4]])

def weights(y,panel):
    counts=Counter(zip(y,panel))
    n=Counter(label for label,key in counts)
    w=np.array([1/(n[i]*counts[i,p]) for i,p in zip(y,panel)])
    return w/w.mean()

def data():
    for path,meta in ((src.BANK,src.META),(bench.ART,bench.META)):
        ensure(digest(path)==file(meta)["sha"],"features")
    with np.load(bench.ART,allow_pickle=False) as a:
        bid,bx,base=a["ids"],a["x"],a["base"]
    with np.load(src.BANK,allow_pickle=False) as a:
        ids,x=a["ids"],a["x"]
    checked=validate944.mask()
    ids,x=ids[checked],x[checked]
    keep=~np.isin(ids[:,5],bid[:,5])
    overlap=int((~keep).sum())
    ids,x=ids[keep],x[keep]
    protected=set(ids[:,5])|set(bid[:,5])
    fallback=sum((ids[:,0]=="cal")&known(ids))<30
    history=[]
    for panel,rows in panels()[0].items():
        for r in rows:
            token=ex.token(r.text)
            if token in protected:continue
            split="cal" if fallback and int(h(r.group),16)%10==0 else "train"
            history.append((split,panel,r.group,"historical",r.model,token,r.text))
    blocked={r[5] for r in history if r[0]=="cal"}
    history=[r for r in history if r[0]=="cal" or r[5] not in blocked]
    tx=src.features([r[-1] for r in history])
    tid=np.asarray([r[:-1] for r in history])
    all_ids=np.concatenate([ids,tid,bid])
    all_x=np.concatenate([x,tx,bx])
    regions={}
    for name in ("train","cal","held","outside","benchmark"):
        ix=all_ids[:,0]==name
        if name in ("train","cal"):ix&=known(all_ids)
        regions[name]=(all_ids[ix],all_x[ix])
    seen=set()
    for part,(rows,_) in regions.items():
        tokens=set(rows[:,5])
        ensure(not seen.intersection(tokens),"split")
        seen.update(tokens)
    return regions,base,dict(benchmark_overlaps=overlap,fallback=bool(fallback),
        omitted_non_target=int((np.isin(ids[:,0],["train","cal"])&~known(ids)).sum()))

def delta(groups,diff):
    keys=np.unique(groups)
    if len(keys)<2:return None
    parts=np.array([[diff[groups==k].sum(),(groups==k).sum()] for k in keys])
    draw=np.random.default_rng(944).integers(len(keys),size=(2000,len(keys)))
    sums=parts[draw].sum(1)
    return np.quantile(sums[:,0]/sums[:,1],[.025,.975]).tolist()

def summary(ids,scores,aux,cos,cuts,benchmark=False):
    y=targets(ids)
    enrolled=y>=0
    valid=ids[:,5]!=""
    groups=ids[:,2] if benchmark else np.array([k.split("/")[0] for k in ids[:,1]])
    session=ids[:,2]
    opened=np.array([m.startswith("outside-") for m in ids[:,4]])
    owners=np.array([k.split("/")[0] for k in ids[:,1]])
    conf=net.confidence(scores,cos)
    out=dict(known=int(enrolled.sum()),valid_known=int((valid&enrolled).sum()),
        outside=int((~enrolled).sum()),valid_outside=int((valid&~enrolled).sum()),
        counts=Counter(ids[:,4].tolist()),groups=len(set(groups)),files=len(set(session)),
        tiers=Counter(ids[:,3].tolist()),known_sessions=len(set(session[enrolled])),
        auxiliary_correct=int(((aux.argmax(1)==GROUP[y])&valid&enrolled).sum()))
    baseline=(scores["linear"].argmax(1)==y)&valid
    for name,z in scores.items():
        hit=(z.argmax(1)==y)&valid
        keep=(conf[name]>=cuts[name])&valid
        fam=softmax(z,axis=1)@np.eye(3)[GROUP]
        family_hit=(fam.argmax(1)==GROUP[y])&valid&enrolled
        def count(ix):
            return dict(known=int((enrolled&ix).sum()),correct=int((hit&ix).sum()),
                kept=int((keep&enrolled&ix).sum()),hits=int((keep&hit&ix).sum()),
                outside=int((~enrolled&ix).sum()),accepted_outside=int((~enrolled&keep&ix).sum()))
        def macro(keys):
            vals=[hit[(keys==k)&enrolled].mean() for k in set(keys[enrolled])]
            return float(np.mean(vals)) if vals else None
        def unknown(mask):
            subset=(mask|enrolled)&valid
            return dict(count(mask),auc=float(roc_auc_score(enrolled[subset],conf[name][subset]))
                        if len(set(enrolled[subset]))==2 else None)
        out[name]=dict(count(np.ones(len(y),bool)),family_correct=int(family_hit.sum()),
            family_only=int((family_hit&~hit).sum()),macro=macro(y),session_mean=macro(session),
            delta95=delta(groups[enrolled],(hit.astype(float)-baseline)[enrolled]),
            auc=float(roc_auc_score(enrolled[valid],conf[name][valid])) if len(set(enrolled[valid]))==2 else None,
            open_family=unknown(opened),older=unknown(~opened&~enrolled),
            by_owner={m:count(owners==m) for m in sorted(set(owners.tolist()))},
            by_tier={m:count(ids[:,3]==m) for m in sorted(set(ids[:,3].tolist()))},
            by_version={m:count(ids[:,4]==m) for m in sorted(set(ids[:,4].tolist()))},
            by_source={m:count(ids[:,1]==m) for m in sorted(set(ids[:,1].tolist()))})
    return out

def main():
    regions,base,meta=data()
    train,x=regions["train"]
    cal,cx=regions["cal"]
    y=targets(train)
    panel=np.where(train[:,3]=="historical",train[:,1],"research")
    w=weights(y,panel)
    for k,(rows,_) in regions.items():print(k,len(rows),int(known(rows).sum()),flush=True)
    meta.update(training=Counter(train[:,4].tolist()),research=Counter(train[panel=="research",4].tolist()),
        calibration=Counter(cal[:,4].tolist()),cal_sources=Counter(cal[:,1].tolist()),
        bank=digest(src.BANK),benchmark_sha=digest(bench.ART))
    p=net.train(x,y,w)
    meta["sha"]=net.persist(p)
    scores,_,cos=net.predict(cx,p)
    cuts={k:float(np.quantile(s,.25)) for k,s in net.confidence(scores,cos).items()}
    meta["cuts"]=cuts
    for k in ("held","outside","benchmark","pooled_work"):
        if k=="pooled_work":
            ids,tx=[np.concatenate(pair) for pair in zip(regions["held"],regions["outside"])]
        else:ids,tx=regions[k]
        if not len(ids):continue
        scores,aux,cos=net.predict(tx,p)
        if k=="benchmark":
            scores["original"]=base
        r=meta[k]=summary(ids,scores,aux,cos,cuts|{"original":0},k=="benchmark")
        print(k,[(m,r[m]["correct"],r[m]["kept"],r[m]["hits"],r[m]["accepted_outside"]) for m in scores])
    if net.META.exists():ensure(file(net.META)==meta,"replay")
    else:save(net.META,meta)

if __name__=="__main__":
    net.torch.set_num_threads(1)
    with threadpool_limits(1):v.work.guarded(main)
