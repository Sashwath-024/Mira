"""Report the locked estimand and all descriptive outcomes, including abstentions."""
import re
from .data import rows,TEST
from .model import ROOT,read,FIT,AUDIT,np,ensure,load,evidence,methods,file,save,digest,cut,threadpool_limits
RESULT=ROOT/"reports/fresh.json"
LABELS=("GPT","Claude","Gemini","Mistral","Llama","outside","DeepSeek")

def paired(y,old,new):
    rng=np.random.default_rng(8217)
    gains=[]
    for j in range(3):
        d=(new[y==j]==j).astype(float)-(old[y==j]==j)
        gains.append(rng.choice(d,size=(10000,len(d))).mean(1))
    return np.quantile(np.mean(gains,axis=0),[.025,.975]).tolist()

def stats(y,valid,p,score,threshold):
    known=y<5
    accepted=(score>=threshold)&valid
    correct=(p.argmax(1)==y)&valid
    def counts(mask):
        n=int(mask.sum())
        hits=int((correct&mask).sum())
        keep=int((accepted&mask).sum())
        both=int((accepted&correct&mask).sum())
        return dict(n=n,correct=hits,accuracy=hits/n,accepted=keep,coverage=keep/n,
                    retained_correct=both,selective=both/keep if keep else None)
    per={LABELS[i]:counts(y==i) for i in np.unique(y[known])}
    out=dict(per=per,macro_coverage=float(np.mean([x["coverage"] for x in per.values()])),known=counts(known),macro=np.mean([x["accuracy"] for x in per.values()]).item())
    if (~known).any():
        t=cut(score[known],y[known])
        matched=(score>=t)&valid
        out.update(matched_coverage=float(np.mean([matched[y==i].mean() for i in np.unique(y[known])])),
                   outside={LABELS[i] if i!=5 else "first":dict(n=int((y==i).sum()),accepted=int(accepted[y==i].sum()),
                   matched=int(matched[y==i].sum())) for i in np.unique(y[~known])})
    return out

def evaluate():
    info=file(FIT)
    ensure(info["audit"]==digest(AUDIT),"audit")
    models=load(info)
    tests={}
    data=read()
    old=[(r[0],r[3],r[4],r[5],r[7]) for r in rows() if r[0] not in ("train","cal","dev")]
    def test(name,a):
        ts=[r[4] for r in a]
        y=np.array([r[3] for r in a])
        valid=np.array([bool(t.strip()) for t in ts])
        v=evidence(models,ts)
        m=methods(v,info["choice"])
        out={k:stats(y,valid,p,s,info["cuts"][k]) for k,(p,s) in m.items()}
        for record in out.values():
            outside=record.get("outside",{})
            if "first" in outside:
                label=name if name in TEST else "Grok" if name in ("share","plain") else "Qwen"
                outside[label]=outside.pop("first")
        if name=="share":
            out["interval"]=paired(y,m["base"][0].argmax(1),m["specialist"][0].argmax(1))
            out["gain"]=out["specialist"]["macro"]-out["base"]["macro"]
        tests[name]=out
        print(name,[(k,round(out[k]["macro"],4),round(out[k]["known"]["coverage"],4)) for k in m],flush=True)
    a=[r for r in data if r[0] in ("share","grok")]
    test("share",a)
    test("plain",[[*r[:4]," ".join(re.sub(r"[*_#\x60>~]","",r[4]).split())] for r in a])
    test("reddgr",[r for r in data if r[0]=="reddgr"])
    for s in sorted(set(r[0] for r in old)):
        a=[r for r in old if r[0]==s]
        test(s,a)
        if s=="alpaca":
            for key in TEST:
                test(key,[r for r in a if r[3]<5]+[r for r in data if r[0]==key])
    result=dict(fit=digest(FIT),tests=tests)
    if RESULT.exists():
        ensure(result==file(RESULT),"repeat")
    else:
        save(RESULT,result)

if __name__=="__main__":
    with threadpool_limits(limits=1):
        evaluate()
