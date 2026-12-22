"""Only explicit older release controls from 951 enter the negative bank."""
from . import transfer949 as r, agent950 as ag, delta951 as d, project953 as project
from .transfer949 import net,ev,np,ROOT,ex,file,digest,threadpool_limits,ensure,softmax

def screen(parts,old):
    ids,x=parts["developer"]
    fit,cal=r.gate.partition(ids,"")
    rows,tx=parts["team_train"]
    ix,cx=parts["team_cal"]
    bank=r.load(d.ART,d.REPORT)
    mask=bank["ids"][:,3]=="reply"
    controls=bank["ids"][mask]
    ensure(len(controls)==500 and not ev.known(controls).any(),"negative controls")
    for a,_ in parts.values():
        ensure(not np.isin(controls[:,5],a[:,5]).any(),"prefix overlap")
    pos=[x[fit&ev.known(ids)],tx[ev.known(rows)]]
    neg=[x[fit&~ev.known(ids)],tx[rows[:,4]==r.team.KIMI],bank["x"][mask]]
    z=np.vstack(pos+neg)
    y=np.arange(len(z))<sum(map(len,pos))
    w=np.concatenate([np.full(len(b),len(z)/(2*len(block)*len(b))) for block in (pos,neg) for b in block])
    model=net.LogisticRegression(alpha=1.,max_iter=500).fit(net.scale(z,old),y,sample_weight=w)
    ensure(max(model.n_iter_)<500,"convergence")
    cuts=[float(np.quantile(model.decision_function(net.scale(b,old)),.15)) for b in (x[cal],cx[ev.known(ix)])]
    return model.coef_[0],model.intercept_[0],min(cuts)

def matched(score,known,k):
    if k==0:return np.zeros(len(score),bool)
    return score>=np.sort(score[known])[-k]

def compare(ids,x,old,base,new,gates,key):
    y=ev.targets(ids)
    known=y>=0
    valid=ids[:,5]!=""
    outside=valid&~known
    groups=ids[:,7 if key=="team_test" else 2]
    out=dict(known=int(known.sum()),outside=int(outside.sum()),versions=len(set(y[known])))
    hits=[]
    if known.any():
        for name,m in (("baseline",base),("conditional",new)):
            z=net.predict(x,m)[0]["neural"]
            hit=(z.argmax(1)==y)&valid
            hits.append(hit)
            fam=(softmax(z,axis=1)@np.eye(3)[net.GROUP]).argmax(1)
            out[name]=dict(hits=int(hit.sum()),family=int(((fam==net.GROUP[y])&known&valid).sum()),
                macro=float(np.mean([hit[y==i].mean() for i in np.unique(y[known])])),
                by={str(m):int(hit[ids[:,4]==m].sum()) for m in set(ids[known,4])})
        out["change95"]=ev.delta(groups[known],(hits[1].astype(float)-hits[0])[known])
    if key=="developer":return out
    fixed=hits[0] if hits else np.zeros(len(y),bool)
    def counts(take):
        return dict(kept=int((take&known).sum()),correct=int((take&fixed).sum()),
                    false_accepts=int((take&outside).sum()))
    takes=[]
    for name,(w,b,cut) in gates.items():
        score=net.scale(x,old)@w+b
        take=(score>=cut)&valid
        takes.append(take)
        out[name]=counts(take)
        if known.any() and outside.any():
            out[name]["matched"]=counts(valid&matched(score,known&valid,out["original"]["kept"]))
    if outside.any():
        out["false_change95"]=ev.delta(groups[outside],(takes[1].astype(float)-takes[0])[outside])
    return out

def evaluate(parts,p):
    old=r.load(net.ART,net.META)
    base=r.load(r.ART,r.REPORT)
    gates=dict(original=(base["gate_w"],base["gate_b"],file(r.REPORT)["cuts"]["mixed"]),
               expanded=screen(parts,old))
    w,b,c=gates["expanded"]
    gatepath=ex.RUN/"screen954.npz"
    ag.persist(gatepath,w=w,b=b,cut=c)
    out=dict(cut=c,screen_sha=digest(gatepath),sha=digest(ex.RUN/"conditional954.npz"))
    for key in ("team_test","external","developer","benchmark","forms"):
        a=out[key]=compare(*parts[key],old,base,p,gates,key)
        print(key,a["known"],a["baseline"]["hits"],a["conditional"]["hits"],a.get("original"),a.get("expanded"),flush=True)
    ag.record(ROOT/"reports/conditional954.json",out)

if __name__=="__main__":
    net.torch.set_num_threads(1)
    with threadpool_limits(1):
        with np.load(ex.RUN/"conditional954.npz",allow_pickle=False) as a:evaluate(r.inputs(),dict(a))
