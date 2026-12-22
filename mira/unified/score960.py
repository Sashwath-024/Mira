"""Frozen calibrated single-answer comparisons. No test source routing."""
from .model960 import (sp,s,q,sol958,net,ev,np,ROOT,ex,file,digest,ensure,softmax,r,threadpool_limits,ag,
                       torch,ART,REPORT,reference,evidence,scores,split,centered)
from collections import Counter

def calibrate(parts,bank,model,old,base,g):
    rows,cx=split(bank,"cal")
    ensure(ev.known(rows).all(),"cal")
    z=net.predict(cx,base)[0]["neural"]
    factors=[float(centered(z).std()/a.std()) for a in evidence(net.scale(cx,old),model)]
    ids,x=parts["developer"]
    team,tx=parts["team_cal"]
    cal=[scores(net.scale(b,old),model,g) for b in (cx,x[r.gate.partition(ids,"")[1]],tx[ev.known(team)])]
    sd=np.vstack(cal).std(0)
    ks=[int((b[:,0]>=g["cut"]).sum()) for b in cal]
    ensure(min(ks)>0 and sd.min()>0,"calibration")
    limit=min(float(np.sort((b/sd).sum(1))[-k]) for b,k in zip(cal,ks))
    return dict(factors=factors,sd=sd.tolist(),cut=limit,kept=ks,new=[int(((b/sd).sum(1)>=limit).sum()) for b in cal])

def evaluate(key,pair,model,old,base,g,cal):
    ids,x=pair
    y=ev.targets(ids)
    known=y>=0
    valid=ids[:,5]!=""
    outside=~known&valid
    group=ids[:,7 if key=="team_test" else 2]
    z=net.predict(x,base)[0]["neural"]
    x=net.scale(x,old)
    e=[a*b for a,b in zip(evidence(x,model),cal["factors"])]
    variants={"baseline":z}
    for k,b in zip(("linear","neural","fusion"),(*e,(e[0]+e[1])/2)):
        u=z.copy()
        u[:,model["classes"]]+=b
        variants[k]=u
    a=scores(x,model,g)
    adj=(a/cal["sd"]).sum(1)
    ref=valid&(a[:,0]>=g["cut"])
    masks=dict(original=ref,support=valid&(adj>=cal["cut"]),
               matched=valid&s.matched(adj,known&valid,int((ref&known).sum())))
    out=dict(known=int(known.sum()),outside=int(outside.sum()),counts=Counter(ids[:,4].tolist()))
    for k,m in masks.items():
        out[k]=dict(kept=int((m&known).sum()),accepted=int((m&outside).sum()),
            by={str(label):int((m&(ids[:,4]==label)).sum()) for label in set(ids[outside,4])})
    if outside.any():
        diff=masks["support"].astype(float)-ref
        out["false_delta95"]=ev.delta(group[outside],diff[outside])
    hits={}
    for k,v in variants.items():
        hit=hits[k]=valid&(v.argmax(1)==y)
        fam=(softmax(v,axis=1)@np.eye(3)[net.GROUP]).argmax(1)
        out[k]=dict(correct=int(hit.sum()),family=int((known&valid&(net.GROUP[y]==fam)).sum()),
            macro=float(np.mean([hit[y==j].mean() for j in set(y[known])])),
            by={str(label):int(hit[ids[:,4]==label].sum()) for label in set(ids[known,4])},
            retained={name:int((hit&m).sum()) for name,m in masks.items()})
    out["delta95"]=ev.delta(group[known],(hits["fusion"].astype(float)-hits["baseline"])[known])
    if key=="speech":
        blocks={}
        for i in np.flatnonzero(known):blocks.setdefault(group[i],set()).add(y[i])
        n=len(set(y[known]))
        out["complete_groups"]=sum(len(u)==n for u in blocks.values())
        out["max_shared"]=max(map(len,blocks.values()))
        mask=np.array([len(blocks.get(k,()))==n for k in group])&known
        out["complete_hits"]={k:int(hit[mask].sum()) for k,hit in hits.items()}
    print(key,out["known"],[out[k]["correct"] for k in variants],
          [(out[k]["kept"],out[k]["accepted"]) for k in masks],flush=True)
    return out

def main():
    old,base=reference()
    path=ex.RUN/"screen954.npz"
    ensure(digest(path)==file(ROOT/"reports/conditional954.json")["screen_sha"],"gate")
    with np.load(path,allow_pickle=False) as a:g=dict(a)
    bank=r.load(sp.ART,sp.REPORT)
    parts=r.inputs()
    parts["speech"]=split(bank,"test")
    for key,module in (("project",q.p),("strict",q.prior),("supplement",q),("sol",sol958)):
        b=r.load(module.ART,module.REPORT)
        parts[key]=b["ids"],b["x"]
    ids=bank["ids"]
    for label in ("train","test","cal"):
        ix=ids[:,0]==label
        ensure(not np.isin(ids[ix,2],ids[~ix,2]).any(),"group")
    for k,(rows,_) in parts.items():
        if k!="speech":ensure(not np.isin(rows[:,5],ids[:,5]).any(),"overlap")
    ensure(len(set(ids[:,5]))==len(ids),"duplicate")
    with np.load(ART,allow_pickle=False) as a:model=dict(a)
    cal=calibrate(parts,bank,model,old,base,g)
    out=dict(calibration=cal,sha=digest(ART))
    for key in ("speech","project","strict","supplement","sol","team_test","external","benchmark","forms"):
        out[key]=evaluate(key,parts[key],model,old,base,g,cal)
    ag.record(REPORT,out)

if __name__=="__main__":
    torch.set_num_threads(1)
    with threadpool_limits(1):main()
