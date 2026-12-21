"""Three targeted families and explicit outside rejection, versus the prior ranking."""
from collections import Counter
import numpy as np
from scipy.special import softmax
from mira.fresh.transfer import restore,inputs,forward,regress,weights,plain,read,rows,threadpool_limits
from mira.fresh.model import cut
from mira.fresh.data import token
from mira.diverse.data import h,norm
from .data import Row,checked,split,mask,items,file,save,ensure,digest,ROOT,AUDIT
from .exact import RUN,direct,staging

RESULT=ROOT/"reports/current-family.json"
PATH=RUN/"family.npz"
F=("GPT","Claude","Gemini","Mistral","Llama","Qwen","DeepSeek")
SENS=dict(astra="gpt-6.2-astra",sol61="gpt-6.1-sol",sol62="gpt-6.2-sol",fable="claude-fable-5-2",opus="claude-opus-5-5",gemini="gemini-4-carbon")
def historical():
    old=[r for r in rows() if r[0]!="train"]
    alp={r[4]:r[0] for r in old if r[1]=="alpaca"}
    def make(s,g,y,t,label):
        return Row(s,g,label,("gpt-","claude-","gemini-")[y]+label if y<3 else label,mask(t))
    for r in old:
        s,p,_,g,k,y,v,t=r[:8]
        if s in ("dev","cal"):
            s+="/"+p
        if s=="sensus" and v in SENS:
            yield Row(s,g,v,SENS[v],mask(t))
        else:
            yield make(s,g,y,t,F[y])
    for f,p in items("background"):
        for r in file(p):
            k=h(norm(r["instruction"]))
            if alp.get(k) in ("dev","cal"):
                ensure(r["generator"]==f.split("/")[1],"gemma")
                yield make(alp[k]+"/gemma",k,3,r["output"],r["generator"])
    for s,g,k,y,t in read():
        if s in ("train","negative","positive"):
            continue
        label="Grok" if s=="grok" else F[y] if y<3 else s
        if s=="grok":
            s="share"
        if s in ("cal","dev","share"):
            yield make(s+"/plain" if s!="share" else "plain",g,y,plain(t),label)
        yield make(s+"/chat" if s in ("cal","dev") else s,g,y,t,label)

def partitions():
    a=checked()
    hist=list(historical())
    held=[r for r in a if r.source=="prong4"]
    fresh=split([r for r in a if r.source in ("prong1","prong2","prong3")],held)
    fresh.extend(r for r in a if r.source=="write" and r.y<3)
    test=[r for r in a if r.source in ("forms","science","prong4","essay","dec") or r.source=="write" and r.y==3]
    test.extend(r for r in hist if "/" not in r.source)
    dev=[r for r in hist if r.source.startswith("dev/")]
    cal=[r for r in hist if r.source.startswith("cal/")]
    # New Gemma negatives must be separate from historical evaluation answers.
    def filter_new(a,b):
        keys={token(r.text) for r in b}
        return [r for r in a if not r.source.endswith("gemma") or r.text and token(r.text) not in keys]
    cal=filter_new(cal,[r for r in hist if "/" not in r.source])
    dev=filter_new(dev,cal+[r for r in hist if "/" not in r.source])
    return dev,fresh,cal,test

def design(models,ts):
    x,b,_=inputs(models,ts)
    p=softmax(forward(x,models["stack"]),axis=1)
    prior=np.log(p[:,:3].max(1))+.5*forward(b,models["gate"]).ravel()
    return x,np.hstack((x,b)),p,prior

def infer(models,pars,ts):
    x,b,p,prior=design(models,ts)
    now=softmax(forward(x,pars["classifier"]),axis=1)
    score=np.log(now.max(1))+.5*forward(b,pars["filter"]).ravel()
    return {"prior":(p[:,:3],prior),"confidence":(now,np.log(now.max(1))),"target":(now,score)}

def fit(models,dev,fresh,cal):
    x,b,_,_=design(models,[r.text for r in dev+fresh])
    y=np.array([r.y for r in dev+fresh])
    known=y<3
    cells=np.array([r.source+"/"+(str(r.y) if r.y<3 else r.model) for r in dev+fresh])
    w=weights(cells[known])
    pars={"classifier":regress(x[known],y[known],w)}
    ky=known[:len(dev)]
    w=np.zeros(len(dev))
    for idx in (ky,~ky):
        w[idx]=.5*weights(cells[:len(dev)][idx])
    pars["filter"]=regress(b[:len(dev)],ky.astype(int),w)
    scores=infer(models,pars,[r.text for r in cal])
    y=np.array([r.y for r in cal])
    saved={}
    for key,(_,v) in scores.items():
        neg={}
        for m in sorted(set(r.model for r in cal if r.y==3)):
            z=np.sort(v[[r.model==m for r in cal]])[::-1]
            neg[m]=float(np.nextafter(z[int(.1*len(z))],np.inf))
        strict=max(neg.values())
        saved[key]=dict(strict=strict,standard=cut(v[y<3],y[y<3]),cuts=neg,
            known=int((y<3).sum()),strict_known=int(((y<3)&(v>=strict)).sum()),
            outside={m:[sum(int(s>=strict) for r,s in zip(cal,v) if r.model==m),sum(r.model==m for r in cal)] for m in neg})
    return pars,saved

def metrics(a,p,s,cuts):
    y=np.array([r.y for r in a])
    valid=np.array([bool(r.text) for r in a])
    known=y<3
    hit=(p.argmax(1)==y)&valid
    levels={k:cuts[k] for k in ("strict","standard")}
    if known.any():
        levels["matched"]=cut(s[known],y[known])
    def count(idx):
        return dict(n=int(idx.sum()),valid=int(valid[idx].sum()),right=int(hit[idx].sum()),
              filters={k:[int((valid[idx]&(s[idx]>=t)).sum()),int((hit[idx]&(s[idx]>=t)).sum())] for k,t in levels.items()})
    per={m:count(np.array([r.model==m for r in a])) for m in sorted(set(r.model for r in a))}
    families={F[i]:count(y==i) for i in np.unique(y[known])}
    return dict(known=count(known),outside=count(~known),per=per,families=families,
       macro=float(np.mean([z["right"]/z["n"] for z in families.values()])) if families else None)

def restore_current():
    meta=file(RESULT)
    ensure(meta["sha"]==digest(PATH),"new weights")
    with np.load(PATH,allow_pickle=False) as a:
        pars={k:[a[k+str(i)] for i in range(4)] for k in ("classifier","filter")}
    return pars,meta["cuts"]

def main():
    dev,fresh,cal,test=partitions()
    models,_=restore()
    print(len(dev),len(fresh),len(cal),len(test),flush=True)
    if RESULT.exists():
        pars,cuts=restore_current()
    else:
        pars,cuts=fit(models,dev,fresh,cal)
        with staging(PATH) as tmp:
            with tmp.open("wb") as f:
                np.savez_compressed(f,**{k+str(i):v for k in pars for i,v in enumerate(pars[k])})
    out=dict(audit=digest(AUDIT),sha=digest(PATH),cuts=cuts,counts=Counter(r.source for r in dev+fresh+cal),tests={})
    for name in sorted(set(r.source for r in test)):
        names=[name]
        if name in ("phi-2","chatglm2-6b","write"):
            names.append("alpaca")
        a=[r for r in test if r.source==name or r.source in names[1:] and r.y<3]
        if name=="write":
            a=[r for r in test if r.source==name]+[r for r in test if r.source=="dec" and r.y<3]
        result={}
        for k,(p,s) in infer(models,pars,[r.text for r in a]).items():
            result[k]=metrics(a,p,s,cuts[k])
        out["tests"][name]=result
        print(name,result["target"]["macro"],result["target"]["outside"]["filters"],flush=True)
    if RESULT.exists():
        ensure(out==file(RESULT),"replay")
    else:
        save(RESULT,out)

if __name__=="__main__":
    with threadpool_limits(limits=1):
        main()
