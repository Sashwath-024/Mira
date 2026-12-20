"""Prespecified passive comparisons. No deployment or threshold tuning."""
import time,platform,subprocess
import numpy as np
import torch
from threadpoolctl import threadpool_limits
from .data import ROOT,BASE,dataset,direct,ensure,digest,file,save,SEED,NEW
from .models import train,cnn_bank,outputs,thresholds

REPORT=ROOT/"reports/single-results.json"


def rate(a):
    return float(a.mean()) if len(a) else None


def measure(p,y,ok,cut):
    known=y<4
    pred=p.argmax(1)
    hit=(pred==y)&ok
    take=(p.max(1)>=cut)&ok
    fam=(pred//2==y//2)&ok
    return dict(n=int(known.sum()),correct=int(hit[known].sum()),accuracy=rate(hit[known]),
                family=rate(fam[known]),recall=[rate(hit[y==i]) for i in range(4)],
                accepted=int(take[known].sum()),coverage=rate(take[known]),
                correct_accepted=int((take&hit).sum()),selective=rate(hit[known&take]),
                unknown=int((~known).sum()),false_accept=int(take[~known].sum()),
                fa=rate(take[~known]),outside=[rate(take[y==i]) for i in (4,5)],
                confusion=np.eye(5,dtype=int)[np.where(ok[known],pred[known],4)].reshape(-1,4,5).sum(0).tolist()
                          if np.array_equal(y[known],np.tile(np.arange(4),known.sum()//4)) else None)


def paired(p,q,x,y,s,k,d):
    good=x!=""
    diff=((p.argmax(1)==y)&good).astype(int)-((q.argmax(1)==y)&good).astype(int)
    boot=np.zeros(10000)
    rng=np.random.default_rng(SEED)
    delta=[]
    for name in NEW:
        ix=(s=="novel")&(d==name)&(y<4)
        ensure((k[ix].reshape(-1,4)==k[ix].reshape(-1,4)[:,:1]).all(),"grouping")
        a=diff[ix].reshape(-1,4).mean(1)
        delta.append(float(a.mean()))
        for start in range(0,len(boot),250):
            boot[start:start+250]+=a[rng.integers(len(a),size=(250,len(a)))].mean(1)/3
    return dict(delta=float(np.mean(delta)),per_domain=dict(zip(NEW,delta)),interval=np.quantile(boot,[.025,.975]).tolist())


def main():
    x,y,s,k,d=dataset()
    data=digest(ROOT/"reports/single-data.json")
    receipt=file(BASE/"bge.json")
    ensure(receipt["data"]==data and receipt["digest"]==digest(BASE/"bge.npy"),"BGE")
    bge=np.load(BASE/"bge.npy",allow_pickle=False)
    dup=file(BASE/"overlap.json")
    ensure(dup["data"]==data,"overlap")
    near=np.array(dup["near"])
    exact=np.array(dup["exact"])
    run=direct(ROOT/"runs"/f"passive-{time.time_ns()}")
    run.mkdir()
    print(run.name,flush=True)
    params=train(x,y,s,bge)
    np.savez_compressed(run/"linear.npz",**params)
    nets=cnn_bank()
    ids=s!="fit"
    x,y,s,k,d,bge,near,exact=[a[ids] for a in (x,y,s,k,d,bge,near,exact)]
    first=outputs(params,nets,x,bge)
    with np.load(run/"linear.npz",allow_pickle=False) as f:
        second=outputs(dict(f),cnn_bank(),x,bge)
    for name,p in first.items():
        np.testing.assert_array_equal(p,second[name])
    cuts=thresholds({name:p[s=="cal"] for name,p in first.items()})
    counts=np.array([len(t) for t in x])
    groups={"dev":s=="dev","cal":s=="cal","test":s=="test","novel":s=="novel"}
    for role in ("test","novel"):
        a=s==role
        for name in sorted(set(d[a])):
            groups[name]=a&(d==name)
        for name,subset in (("short",counts<=20),("medium",(counts>20)&(counts<200)),("long",counts>=200),
                            ("no_exact",~exact),("no_near",~near),("no_mask",np.array(["[masked]" not in t for t in x])),
                            ("no_markers",np.array([not any(w in t.casefold() for w in
                              ("[masked]","gpt","openai","claude","anthropic","qwen","grok","google","gemini","nano","mini","2024","2025")) for t in x]))):
            groups[role+"_"+name]=a&subset
    results={name:{method:measure(p[ids],y[ids],x[ids]!="",cuts[method]) for method,p in first.items()}
             for name,ids in groups.items()}
    primary=paired(first["ensemble"],first["char"],x,y,s,k,d)
    for method in first:
        results.setdefault("domain_macro",{})[method]={v:float(np.mean([results[n][method][v] for n in NEW]))
            for v in ("accuracy","family","coverage","fa")}
    a=results["domain_macro"]["ensemble"]
    primary["passed"]=bool(primary["delta"]>.05 and primary["interval"][0]>0 and a["accuracy"]>=.70 and
                           a["coverage"]>=.85 and a["fa"]<=.10)
    np.savez_compressed(run/"decisions.npz",y=y,split=s,item=k,domain=d,characters=counts,near=near,exact=exact,**first)
    report=dict(data=data,network=file(BASE/"network.json"),run=run.name,seed=SEED,version=platform.python_version(),
        git=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),cost=0,
        files={n:digest(run/n) for n in ("decisions.npz","linear.npz")},cuts=cuts,results=results,primary=primary)
    save(run/"result.json",report)
    if not REPORT.exists():
        save(REPORT,report)
    else:
        ensure(file(REPORT)["results"]==results,"repeat mismatch")
    print(primary)


if __name__=="__main__":
    torch.set_num_threads(3)
    with threadpool_limits(limits=1,user_api="blas"):
        main()
