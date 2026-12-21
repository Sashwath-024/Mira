"""Exploratory membership calibration, disjoint from decision threshold selection."""
from sklearn.linear_model import LogisticRegression
from .chat import (np,softmax,h,apply,load,restore,inputs,forward,prepare,threadpool_limits,mask,token,
    ROOT,RUN,REPORT,save,digest,file,ensure,staging,checked)
from .rise import rows,OUT
from mira.current.data import family
from mira.current.family import historical

PATH=RUN/"membership.npz"
RESULT=ROOT/"reports/unified-screen.json"

def extract(old,pars,ts):
    x,b,_=inputs(old,ts)
    p=softmax(forward(x,old["stack"]),axis=1)[:,:3]
    g=.5*forward(b,old["gate"]).ravel()+np.log(p.max(1))
    z=sum(apply(k,a,ts)[:,:4] for k,a in pars.items())/2
    q=softmax(z,axis=1)
    v=(p+q[:,:3])/2
    pred=v.argmax(1)
    cond=(p+softmax(z[:,:3],axis=1))/2
    design=np.column_stack([p.max(1),g,np.sort(q[:,:3]),q[:,3],
              np.log(np.maximum(1-q[:,3],1e-12)/np.maximum(q[:,3],1e-12)),
              np.eye(3)[pred],p.argmax(1)==q[:,:3].argmax(1)])
    return design,pred,cond[np.arange(len(ts)),pred],v,g,p.argmax(1)

def membership(design,support,params):
    from scipy.special import expit
    return support*expit(design@params["w"]+params["b"])

def enroll(old,pars,data):
    a=[r for r in data if r[0]=="cal"]
    train=np.array([int(h("split931"+r[3]),16)%2==0 for r in a])
    known=np.array([r[5]<3 for r in a])
    d,y,p,*_=extract(old,pars,[r[7] for r in a])
    clf=LogisticRegression(alpha=2.,class_weight="balanced",max_iter=400)
    clf.fit(d[train],known[train].astype(int))
    ensure(max(clf.n_iter_)<400,"membership")
    params=dict(w=clf.coef_[0],b=clf.intercept_[0])
    s=membership(d,p,params)
    params["cut"]=float(np.quantile(s[known&~train],.3))
    with staging(PATH) as tmp:
        with tmp.open("wb") as f:np.savez(f,**params)
    return dict(sha=digest(PATH),parent=digest(REPORT),fit=int(train.sum()),known_cal=int((known&~train).sum()),
                outside_check=int((~known&~train).sum()),cut=params["cut"])

def reload(meta):
    ensure(meta["parent"]==digest(REPORT) and meta["sha"]==digest(PATH),"calibrator")
    with np.load(PATH,allow_pickle=False) as a:return dict(a)

def compare(old,pars,params,cuts,a):
    ts=[t for y,t in a]
    y=np.array([y for y,t in a])
    batches=[extract(old,pars,ts[i:i+100]) for i in range(0,len(ts),100)]
    d,pred,support,v,g,prior=[np.concatenate(l) for l in zip(*batches)]
    known=y<3
    ok=np.array([bool(t) for t in ts])
    revised=membership(d,support,params)
    first=v.max(1)-np.array(cuts)[pred]
    take=(revised>=params["cut"])&ok
    n=int((take&known).sum())
    def fixed(z):
        return ok&(z>=np.sort(z[known&ok])[-n]) if n else np.zeros(len(y),bool)
    results={}
    for name,accept,label in (("revised",take,pred),("first",ok&(first>=0),pred),
                              ("first_matched",fixed(first),pred),("prior_matched",fixed(g),prior)):
        def stats(idx):
            return [int(idx.sum()),int(accept[idx].sum()),int(((y==label)&accept&idx).sum())]
        results[name]=dict(known=stats(known),outside=stats(~known),by={str(j):stats(y==j) for j in range(3)})
    return results

def main():
    old,_=restore()
    ref=file(REPORT)
    pars=load(ref)
    data,_=prepare()
    meta=file(RESULT) if RESULT.exists() else enroll(old,pars,data)
    params=reload(meta)
    tests={}
    def run(k,a):
        b=tests[k]=compare(old,pars,params,ref["cuts"],a)
        print(k,b["revised"]["known"],b["revised"]["outside"],b["first_matched"]["outside"],flush=True)
    for k in ("share","extra","gata"):
        run(k,[(r[5],r[7]) for r in data if r[0]==k])
    from mira.fresh.data import read
    prior=read()
    ids={r[3] for r in data}|{r[1] for r in prior}
    keys={r[4] for r in data}|{r[2] for r in prior}
    seen={token(r[7]) for r in data}|{token(mask(r[4])) for r in prior}
    chosen=set()
    extra=[]
    import json
    for g,k,y,t in sorted(map(json.loads,checked("chatgpt").read_bytes().splitlines()),key=lambda r:h("more931"+r[0])):
        if g in ids or k in keys or token(mask(t)) in seen:continue
        ids.add(g)
        chosen.add(g)
        seen.add(token(mask(t)))
        keys.add(k)
        extra.append((0,mask(t)))
        if len(extra)==500:break
    ensure(len(chosen)==500 and not chosen.intersection(r[1] for r in prior),"historical overlap")
    run("more_gpt",extra)
    prev=list(historical())
    for s in ("sensus","julis","alpaca"):
        run(s,[(r.y,r.text) for r in prev if r.source==s and (s!="alpaca" or r.y<3 or r.model in ("Qwen","DeepSeek"))])
    source=list(rows())
    for m in OUT:
        run(m,[(family(label),t) for _,_,label,t,_ in source if label==m or label not in OUT])
    if RESULT.exists():
        ensure(all(meta["tests"][k]==v for k,v in tests.items() if k!="more_gpt"),"replay")
    else:
        save(RESULT,{**meta,"tests":tests})
    save(ROOT/"reports/unified-extra.json",dict(groups=len(chosen),sha=h(str(sorted(chosen))),results=tests["more_gpt"]))
if __name__=="__main__":
    with threadpool_limits(limits=1):main()
