"""Frozen 20-way transfer with identical identities across rejection methods."""
from collections import Counter
from . import team949 as team, reject947 as gate
from .reject947 import pi,net,src,ev,np,ROOT,digest,ensure,file,save,threadpool_limits,staging,ex,softmax
from sklearn.metrics import roc_auc_score

REPORT=ROOT/"reports/transfer949.json"
ART=ex.RUN/"transfer949.npz"

def load(art,meta):
    ensure(digest(art)==file(meta)["sha"],"pin")
    with np.load(art,allow_pickle=False) as a:return dict(a)

def inputs():
    parts,_,_=ev.data()
    bank=load(team.ART,team.REPORT)
    ids=bank["ids"]
    for region in ("train","cal","test"):
        ix=ids[:,0]==region
        parts["team_"+region]=ids[ix],bank["x"][ix]
    old=load(pi.ART,pi.INDEX)
    skip={r[5] for ids,x in parts.values() for r in ids}
    skip.update(load(src.BANK,src.META)["ids"][:,5])
    ix=~np.isin(old["ids"][:,5],list(skip))
    ensure(ix.sum()==1635,"pi")
    parts["developer"]=old["ids"][ix],old["x"][ix]
    ids,x=[np.concatenate(pair) for pair in zip(parts["held"],parts["outside"])]
    keep=np.array([not k.startswith("thomasmustier/") for k in ids[:,1]])
    parts["external"]=ids[keep],x[keep]
    forms=ev.panels()[1]["forms"]
    parts["forms"]=np.asarray([("test","forms",r.group,"form",r.model,ex.token(r.text)) for r in forms]),src.features([r.text for r in forms])
    return parts

def train(parts):
    history,x=parts["train"]
    rows,tx=parts["team_train"]
    use=ev.known(rows)
    panel=np.concatenate([np.where(history[:,3]=="historical",history[:,1],"research"),rows[use,1]])
    y=np.concatenate([ev.targets(history),ev.targets(rows[use])])
    print("training",len(y),Counter(rows[use,4].tolist()),flush=True)
    return net.train(np.vstack([x,tx[use]]),y,ev.weights(y,panel))

def screen(parts,old):
    ids,x=parts["developer"]
    fit,cal=gate.partition(ids,"")
    rows,tx=parts["team_train"]
    use=ev.known(rows)|(rows[:,4]==team.KIMI)
    ix,cx=parts["team_cal"]
    y=np.concatenate([ev.known(ids[fit]),ev.known(rows[use])])
    source=np.arange(len(y))<fit.sum()
    counts=Counter(zip(y,source))
    w=np.array([len(y)/(4*counts[i,j]) for i,j in zip(y,source)])
    model=net.LogisticRegression(alpha=1.,max_iter=500).fit(net.scale(np.vstack([x[fit],tx[use]]),old),y,sample_weight=w)
    ensure(max(model.n_iter_)<500,"convergence")
    original=load(gate.ART,gate.REPORT)
    params={"base":original,"mixed":dict(w=model.coef_[0],b=model.intercept_[0])}
    cuts={"original":file(gate.REPORT)["fit"]["cuts"]["screen"]}
    quantiles={}
    for k,a in params.items():
        z=[float(np.quantile(net.scale(b,old)@a["w"]+a["b"],.15)) for b in (x[cal],cx[ev.known(ix)])]
        quantiles[k]=z
        cuts[k]=min(z)
    return params,cuts,quantiles

def evaluate(rows,x,old,new,params,cuts,key):
    y=ev.targets(rows)
    known=y>=0
    valid=rows[:,5]!=""
    result=dict(counts=Counter(rows[:,4].tolist()),known=int(known.sum()),valid=int((known&valid).sum()),
                outside=int((valid&~known).sum()))
    correct={}
    for name,p in (("old",old),("new",new)):
        z=net.predict(x,p)[0]["neural"]
        hit=correct[name]=(z.argmax(1)==y)&valid
        fam=(softmax(z,axis=1)@np.eye(3)[net.GROUP]).argmax(1)
        result[name]=dict(correct=int(hit.sum()),family=int(((fam==net.GROUP[y])&known&valid).sum()),
            macro=float(np.mean([hit[y==j].mean() for j in np.unique(y[known])])),
            by={m:int(hit[rows[:,4]==m].sum()) for m in sorted(set(rows[known,4].tolist()))})
    diff=correct["new"].astype(float)-correct["old"]
    if key=="team_test":
        for i,n in ((2,"episode"),(7,"seed")):result[n+"_delta95"]=ev.delta(rows[known,i],diff[known])
        for i,n in ((6,"role"),(8,"partner")):
            result[n]={}
            for g in sorted(set(rows[known,i].tolist())):
                b=known&(rows[:,i]==g)
                result[n][g]=[int(b.sum()),int(correct["old"][b].sum()),int(hit[b].sum())]
    if key=="developer":return result
    def measure(take):
        take=take&valid
        return dict(kept=int((take&known).sum()),hits=int((take&hit).sum()),accepted=int((take&~known).sum()),
            by={m:[int((take&(rows[:,4]==m)).sum()),int((hit&take&(rows[:,4]==m)).sum())]
                for m in sorted(set(rows[:,4].tolist()))})
    for name,cut in cuts.items():
        a=params["base" if name=="original" else name]
        score=net.scale(x,old)@a["w"]+a["b"]
        r=result[name+"_gate"]=measure(score>=cut)
        if result["outside"]:
            r["auc"]=float(roc_auc_score(known[valid],score[valid]))
            r["matched"]=measure(score>=np.quantile(score[valid&known],.15))
    return result

def main():
    parts=inputs()
    old=load(net.ART,net.META)
    new=train(parts)
    params,cuts,q=screen(parts,old)
    data=new|{"gate_w":params["mixed"]["w"],"gate_b":params["mixed"]["b"]}
    if not ART.exists():
        with staging(ART) as tmp:
            with tmp.open("wb") as f:np.savez_compressed(f,**data)
    with np.load(ART,allow_pickle=False) as a:
        for k,b in data.items():np.testing.assert_allclose(b,a[k],atol=1e-6)
    out=dict(sha=digest(ART),cuts=cuts,quantiles=q)
    for k in ("team_test","external","developer","benchmark","forms"):
        a=out[k]=evaluate(*parts[k],old,new,params,cuts,k)
        print(k,a["known"],a["old"]["correct"],a["new"]["correct"],
              [[a[n][j] for j in ("kept","hits","accepted")] for n in a if n.endswith("_gate")])
    if REPORT.exists():ensure(file(REPORT)==out,"replay")
    else:save(REPORT,out)

if __name__=="__main__":
    net.torch.set_num_threads(1)
    with threadpool_limits(1):src.work.guarded(main)
