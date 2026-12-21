"""937. Keep the two-publisher comparison separate from the exposed Pi diagnostic."""
from . import pair as p
from .pair import (ex,np,work,visible,PAIR,LABELS,file,save,ensure,h,json,ROOT,Counter,re,
                   ThreadPoolExecutor,TARGETS,expit,softmax,xlogy,threadpool_limits)
F="AlinCiocan/fable-5-claude-code-traces"
V="e33ebbca230ae258b2c28aeee9fe3429e7fbeab6"
REPORT=ROOT/"reports/refit937.json"
ART=ex.RUN/"refit937.npz"

def paper(name):
    return set(re.findall(r"(\d{4})[._-](\d{5})",name))

def strict(item):
    def parse(data):
        return work.extract([r for r in data if r.get("type")=="assistant" and
             (r.get("message") or {}).get("stop_reason")=="end_turn"])
    return work.download(item,parse)

def intake(seen):
    t=p.hf("/"+F+"/tree/"+V+"?recursive=true")
    fresh=[[F,V,"cc-by-4.0",a["size"],a.get("lfs",a)["oid"],a["path"]] for a in t if a["path"].endswith(".jsonl")]
    ensure(len(fresh)==18 and sum(r[3] for r in fresh)<51000000,"source")
    items=fresh+p.sources()
    def hold(k):return k==F or k.startswith("Neurips-2026-MLIntern-Repro/")
    papers=set().union(*(paper(r[0]) for r in items if hold(r[0])))
    items=sorted([r for r in items if hold(r[0]) or not paper(r[0])&papers],key=lambda r:not hold(r[0]))
    used=set()
    train=[]
    test=[]
    audit=Counter()
    with ThreadPoolExecutor(4) as pool:
        for i,(c,a) in enumerate(pool.map(strict,items)):
            k,_,_,_,key,_=items[i]
            if key in used:continue
            used.add(key)
            audit.update(c)
            for _,name,s in a:
                label=int(k not in (F,p.SOURCE))
                if name!=LABELS[label]:continue
                token=ex.token(s)
                if token in seen:audit["overlap"]+=1;continue
                seen.add(token)
                (test if hold(k) else train).append((key,label,s))
            if i%40==0:print(i,len(train),len(test),flush=True)
    for a in (train,test):ensure({r[1] for r in a}=={0,1},"support")
    return train,test,dict(audit=audit,source=F,revision=V,grid=h(json.dumps([r[:5] for r in items])),
        projection=h(json.dumps([train,test])),training=Counter(LABELS[r[1]] for r in train))

def weights(train):
    n=Counter((k,y) for k,y,_ in train)
    count=Counter(y for k,y in n)
    return np.array([len(train)/(2*n[k,y]*count[y]) for k,y,_ in train])

def compare(base,logit,y,keys,cal):
    full=base.copy()
    q=expit(logit)
    mass=base[:,PAIR].sum(1)
    full[:,PAIR]=mass[:,None]*np.column_stack([1-q,q])
    known=(y>=0)&~cal
    ensure(not np.any(cal&(y<0)),"negative calibration")
    out=dict(n=int(known.sum()),outside=int((y<0).sum()),files=len(set(keys[known])),
             ceiling=int((known&(mass>np.delete(base,PAIR,axis=1).max(1))).sum()))
    for name,z in (("original",base),("half",.5*(base+full)),("full",full),
                   ("constant_fable",np.broadcast_to(np.eye(20)[PAIR[0]],base.shape)),
                   ("constant_opus",np.broadcast_to(np.eye(20)[PAIR[1]],base.shape))):
        hit=z.argmax(1)==y
        by={TARGETS[j]:[int((known&(y==j)).sum()),int((known&hit&(y==j)).sum())] for j in np.unique(y[known])}
        r=out[name]=dict(correct=int(hit[known].sum()),by=by,balanced=float(np.mean([b/a for a,b in by.values()])),
            file_mean=float(np.mean([hit[known&(keys==k)].mean() for k in sorted(set(keys[known]))])))
        if not cal.any() or name.startswith("constant"):continue
        for k,s in (("maximum",z.max(1)),("entropy",xlogy(z,z).sum(1))):
            for suffix,cut in [("",np.quantile(s[cal],.4)),("_matched",np.sort(s[known])[-int(.6*known.sum())])]:
                take=s>=cut
                r[k+suffix]=dict(cut=float(cut),retained=int((take&known).sum()),
                    correct=int((take&known&hit).sum()),outside=int((take&(y<0)).sum()))
    return out

def main():
    prior,_,_,_=p.panels()
    records,old,receipt=visible.sample(prior)
    check=file(visible.REPORT)
    ensure(all(check[k]==v for k,v in receipt.items()),"replay")
    train,test,result=intake({ex.token(r[3]) for r in records}|{ex.token(r.text) for a in prior.values() for r in a})
    ts=[r[2] for r in test]+[r[3] for r in records]
    base=softmax(ex.Unified().scores(ts)["mean"],axis=1)
    n=len(test)
    y=np.array([TARGETS.index(r[2]) if r[2] in TARGETS else -1 for r in records])
    keys=np.array([r[1] for r in records])
    cal=np.array([k in old for k in keys])
    ensure(visible.scores(base[n:][~cal],y[~cal],keys[~cal])==check["other_sessions"]["frozen"],"frozen")
    logits=p.fit([r[2] for r in train],np.array([r[1] for r in train]),ts,ART,weights(train))
    result["sha"]=p.digest(ART)
    result["external"]=compare(base[:n],logits[:n],np.array([PAIR[r[1]] for r in test]),np.array([r[0] for r in test]),np.zeros(n,bool))
    result["pi"]=compare(base[n:],logits[n:],y,keys,cal)
    print(result["training"],result["external"]["full"],result["pi"]["full"])
    if REPORT.exists():ensure(file(REPORT)==result,"replay")
    else:save(REPORT,result)

if __name__=="__main__":
    with threadpool_limits(1):work.guarded(main)
