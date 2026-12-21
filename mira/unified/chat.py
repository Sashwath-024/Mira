"""Separate three-family screen with enrolled outside examples and frozen display coverage."""
from collections import Counter
import numpy as np
from scipy.special import softmax
from mira.fresh.data import read,checked,token
from mira.fresh.transfer import restore,inputs,forward,threadpool_limits
from mira.current.data import mask
from mira.diverse.linear import featurize,apply
from .rise import ROOT,BASE,save,file,digest,direct,ensure,json,h,staging

RUN=ROOT/"runs/unified-931"
REPORT=ROOT/"reports/unified-chat.json"
ART=RUN/"chat.npz"
LABELS=("GPT","Claude","Gemini","Grok")
def prepare():
    data=read()
    ids={r[1] for r in data}
    keys={r[2] for r in data}
    seen={token(r[4]) for r in data}
    audit=Counter()
    for name,quotas in [("grok",(("train",1200),("cal",300),("extra",500))),("chatgpt",(("extra",500),))]:
        cells=[s for s,n in quotas for _ in range(n)]
        n=0
        with checked(name).open(encoding="utf8") as f:
            for g,k,y,t in sorted(map(json.loads,f),key=lambda a:h("931/"+a[0])):
                if n>=len(cells):break
                if g in ids or k in keys or token(t) in seen:
                    audit[name+"_blocked"]+=1
                    continue
                ids.add(g)
                keys.add(k)
                seen.add(token(t))
                data.append([cells[n],g,k,5 if name=="grok" else 0,t])
                n+=1
        audit[name+"_new"]=n
    for person,g,version,t in file(BASE/"gata.json"):
        if g in ids or token(t) in seen:
            audit["gata_blocked"]+=1
            continue
        data.append(["gata",g,person,0,t])
        ids.add(g)
        seen.add(token(t))
    out=[]
    for s,g,k,y,t in data:
        if s in ("train","cal","share","grok","extra","gata"):
            out.append(["share" if s=="grok" else s,"chat","thread",g,k,min(y,3),"one",mask(t)])
    ensure(len({r[3] for r in out})==len(out),"threads")
    audit.update(r[0]+"/"+LABELS[r[5]] for r in out)
    return out,audit

def fit(train):
    pars={}
    meta={}
    for kind in ("word","char"):
        p,meta[kind]=featurize(kind,train)
        pars.update({kind+k:v for k,v in p.items()})
    with staging(ART) as tmp:
        with tmp.open("wb") as f:np.savez_compressed(f,**pars)
    return meta

def load(meta):
    ensure(digest(ART)==meta["sha"],"gate")
    with np.load(ART,allow_pickle=False) as a:
        return {kind:{k:a[kind+k] for k in ("idf","w")} for kind in ("word","char")}

def probabilities(old,pars,ts):
    x,b,_=inputs(old,ts)
    p=softmax(forward(x,old["stack"]),axis=1)
    prior=np.log(p[:,:3].max(1))+.5*forward(b,old["gate"]).ravel()
    q=softmax(sum(apply(k,a,ts)[:,:4] for k,a in pars.items())/2,axis=1)
    combined=(p[:,:3]+q[:,:3])/2
    return combined,p[:,:3],prior

def calibrate(p):
    y=p.argmax(1)
    return [float(np.quantile(p[y==i,i],.3)) for i in range(3)]

def screen(p,cuts):
    pred=p.argmax(1)
    return pred,p.max(1)>=np.array(cuts)[pred]

def evaluate(old,pars,cuts,ts,y,groups):
    result=[probabilities(old,pars,ts[i:i+96]) for i in range(0,len(ts),96)]
    p,q,s=[np.concatenate(a) for a in zip(*result)]
    pred,keep=screen(p,cuts)
    ok=np.array([bool(t) for t in ts])
    keep&=ok
    y=np.array(y)
    known=y<3
    correct=(pred==y)&ok
    ref=(q.argmax(1)==y)&ok
    n=int((known&keep).sum())
    threshold=np.sort(s[known&ok])[-n] if n else np.inf
    match=(s>=threshold)&ok
    def count(m):
        return dict(n=int(m.sum()),accepted=int(keep[m].sum()),correct_accepted=int((correct&keep)[m].sum()),
            correct=int(correct[m].sum()),prior_correct=int(ref[m].sum()),prior_accepted=int(match[m].sum()),
            prior_correct_accepted=int((ref&match)[m].sum()))
    return dict(groups=len(set(groups)),known=count(known),outside=count(~known),
       per={LABELS[i] if i<3 else "outside":count(y==i) for i in np.unique(y)},
       macro=float(np.mean([correct[y==i].mean() for i in np.unique(y[known])])),
       prior_macro=float(np.mean([ref[y==i].mean() for i in np.unique(y[known])])))

def main():
    direct(RUN).mkdir(exist_ok=True)
    data,audit=prepare()
    print(audit,flush=True)
    old,_=restore()
    if REPORT.exists():
        meta=file(REPORT)
    else:
        info=fit([r for r in data if r[0]=="train"])
        meta=dict(fits=info,audit=audit,sha=digest(ART),gata=digest(BASE/"gata.json"))
    pars=load(meta)
    cal=[r[7] for r in data if r[0]=="cal" and r[5]<3]
    cuts=calibrate(probabilities(old,pars,cal)[0])
    out={}
    def run(name,a):
        result=evaluate(old,pars,cuts,[r[7] for r in a],[r[5] for r in a],[r[4] for r in a])
        out[name]=result
        print(name,result["known"],result["outside"],flush=True)
    for name in ("cal","share","extra","gata"):
        run(name,[r for r in data if r[0]==name])
    from mira.current.family import historical
    from .rise import rows,OUT
    tests=list(historical())
    for name in ("sensus","julis","alpaca"):
        run(name,[[None]*4+[r.group,r.y,None,r.text] for r in tests if r.source==name and (name!="alpaca" or r.model in ("DeepSeek","Qwen") or r.y<3)])
    from mira.current.data import family
    for m in OUT:
        run(m,[[None]*4+[k,family(model),None,t] for task,k,model,t,_ in rows() if model==m or model not in OUT])
    save(REPORT,dict(**{k:v for k,v in meta.items() if k not in ("cuts","tests")},cuts=cuts,tests=out))
if __name__=="__main__":
    with threadpool_limits(limits=1):main()
