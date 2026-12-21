"""Frozen transfer study. Fit on development only. Calibrate on separate threads."""
import re
from sklearn.linear_model import LogisticRegression
from .model import np,load,softmax,params,folder,read,ROOT,file,digest,ensure,save,FIT,RUN,RESULT,evidence,apply,fit,threadpool_limits
from .data import rows,BASE,TRAIN,norm,h,clean,direct,staging
from .evaluate import stats,TEST
from .interviews import PATH

REPORT=ROOT/"reports/fresh-balanced.json"
WEIGHTS=RUN/"balanced.npz"

def plain(t):
    return " ".join(re.sub(r"[*_#\x60>~]","",t).split())

def inputs(models,ts):
    v=evidence(models,ts)
    def block(k,texts):
        return np.vstack([apply("char",models[k],texts[i:i+128]) for i in range(0,len(ts),128)])
    v["mixed"]=block("mixed",ts)
    v["plain"]=block("plain",[plain(t) for t in ts])[:,:3]
    z=[]
    gate=[v["odds"][:,None]]
    for k in ("base","mixed","char","word","plain"):
        a=v[k]
        z.append(a-a.mean(1,keepdims=True))
        p=np.sort(softmax(a,axis=1))
        gate.append(np.column_stack((p[:,-1],p[:,-1]-p[:,-2],-(p*np.log(p+1e-16)).sum(1))))
    z.append(np.array([[np.log1p(len(t))]+[np.log1p(t.count(s)) for s in ("\n","\n\n","**"," - ","#","  ","•","—",":")] for t in ts]))
    return np.hstack(z),np.hstack(gate),softmax(v["base"],axis=1)

def weights(groups):
    _,rev,n=np.unique(groups,return_inverse=True,return_counts=True)
    return 1/(len(n)*n[rev])

def regress(x,y,w):
    mu=w@x
    sd=np.maximum(np.sqrt(w@((x-mu)**2)),1e-5)
    z=np.clip((x-mu)/sd,-4,4)
    lr=LogisticRegression(alpha=10.,max_iter=500,tol=1e-7)
    lr.fit(z,y,sample_weight=1000*w)
    ensure(lr.n_iter_.max()<500,"convergence")
    return [mu,sd,lr.coef_,lr.intercept_]

def forward(x,pars):
    mu,sd,w,b=pars
    return np.clip((x-mu)/sd,-4,4)@w.T+b

def predict(models,ts):
    x,b,base=inputs(models,ts)
    p=softmax(forward(x,models["stack"]),axis=1)
    s=np.log(p.max(1))
    return {"base":(base,np.log(base.max(1))),"transfer":(p,s),
            "reject":(p,s+.5*forward(b,models["gate"]).ravel())}

def domains(data,old,s):
    a=[(r[0],r[3],r[4]) for r in data if r[0]==s]
    a.extend([("plain",y,plain(t)) for _,y,t in a])
    a.extend([(r[1],r[5],r[7]) for r in old if r[0]==s])
    w=np.zeros(len(a))
    names=np.array([r[0] for r in a])
    labels=np.array([r[1] for r in a])
    ensure(len(np.unique(names))==4,"domains")
    for name in np.unique(names):
        idx=names==name
        w[idx]=weights(labels[idx])/4
    return [r[2] for r in a],np.array([r[1] for r in a]),w

def initial():
    report=file(RESULT)
    run=folder(report["run"])
    ensure(digest(run/"mixed.npz")==report["linear"]["mixed"]["sha"],"base")
    return dict(**load(file(FIT)),mixed=params(run,"mixed"))

def restore():
    info=file(REPORT)
    ensure(digest(WEIGHTS)==info["sha"] and digest(FIT)==info["fit"],"artifact")
    m=initial()
    with np.load(WEIGHTS,allow_pickle=False) as p:
        m["plain"]=dict(idf=p["idf"],w=p["w"])
        for name in ("gate","stack"):
            m[name]=[p[name+str(i)] for i in range(4)]
    return m,info["cuts"]

def train(data,old):
    models=initial()
    meta=file(ROOT/"reports/fresh-transfer.json")["plain"]
    ensure(digest(RUN/"plain.npz")==meta["sha"],"plain")
    with np.load(RUN/"plain.npz",allow_pickle=False) as p:
        models["plain"]=dict(p)
    ts,y,w=domains(data,old,"dev")
    x,b,_=inputs(models,ts)
    models["stack"]=regress(x,y,w)
    keys={r[4] for r in old if r[0]=="dev" and r[1]=="alpaca"}
    neg=[]
    manifest=file(BASE/"background.json")
    for k in TRAIN:
        path=direct(BASE/(k+".raw"))
        ensure(digest(path)==manifest[k]["sha256"],"input")
        neg.extend(clean(r["output"]) for r in file(path) if h(norm(r["instruction"])) in keys)
    ensure(len(neg)==240,"background")
    from .data import token
    held={token(r[7]) for r in old if r[0]!="dev"}
    held.update(token(r[4]) for r in data if r[0] not in ("train","dev","positive","negative"))
    ensure(digest(PATH)==file(BASE/"interviews.json")["sha"],"interviews")
    held.update(token(t) for t in PATH.read_text(encoding="utf8").splitlines())
    neg=[t for t in neg if t and token(t) not in held]
    bg=inputs(models,neg)[1]
    models["gate"]=regress(np.vstack([b,bg]),np.r_[np.ones(len(b)),np.zeros(len(bg))],np.r_[.5*w,np.full(len(bg),.5/len(bg))])
    ts,y,w=domains(data,old,"cal")
    cuts={}
    for k,(_,s) in predict(models,ts).items():
        idx=np.argsort(s)
        cuts[k]=float(s[idx[np.searchsorted(w[idx].cumsum(),.2-1e-12)]])
    with staging(WEIGHTS) as tmp:
        with tmp.open("wb") as f:
            np.savez_compressed(f,**models["plain"],**{k+str(i):v for k in ("gate","stack") for i,v in enumerate(models[k])})
    return models,dict(sha=digest(WEIGHTS),plain=meta,cuts=cuts,fit=digest(FIT),negative_count=len(neg))

def main():
    data=read()
    old=[r for r in rows() if r[0]!="train"]
    if REPORT.exists():
        models,_=restore()
        info=file(REPORT)
        expected=info.pop("tests")
    else:
        models,info=train(data,old)
        expected=None
    tests={}
    def test(name,a):
        ts=[t for y,t in a]
        y=np.array([y for y,t in a])
        valid=np.array([bool(t.strip()) for t in ts])
        out=tests[name]={}
        for k,(p,s) in predict(models,ts).items():
            r=out[k]=stats(y,valid,p,s,info["cuts"][k])
            outside=r.get("outside",{})
            if "first" in outside:
                label=name if name in TEST else "Grok" if name in ("share","plain") else "Qwen"
                outside[label]=outside.pop("first")
        print(name,[round(r["macro"],4) for r in out.values()],flush=True)
    a=[(r[3],r[4]) for r in data if r[0] in ("share","grok")]
    test("share",a)
    test("plain",[(y,plain(t)) for y,t in a])
    test("reddgr",[(r[3],r[4]) for r in data if r[0]=="reddgr"])
    for s in sorted(set(r[0] for r in old)-{"dev","cal"}):
        a=[(r[5],r[7]) for r in old if r[0]==s]
        test(s,a)
        if s=="alpaca":
            for k in TEST:
                test(k,[(y,t) for y,t in a if y<5]+[(r[3],r[4]) for r in data if r[0]==k])
    info["interviews"]=file(BASE/"interviews.json")
    ensure(digest(PATH)==info["interviews"]["sha"],"interviews")
    test("interviewer",[(1,t) for t in PATH.read_text(encoding="utf8").split("\n")])
    if expected is None:
        save(REPORT,dict(**info,tests=tests))
    else:
        ensure(tests==expected,"replay")

if __name__=="__main__":
    with threadpool_limits(limits=1):
        main()
