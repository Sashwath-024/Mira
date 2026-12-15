"""One frozen evaluation after development selection. Store private scores for independent replay."""
import json,platform,time,subprocess
import numpy as np
import torch
from scipy.special import softmax
from threadpoolctl import threadpool_limits
from .collect import ROOT,direct,file,save,digest,ensure,hashlib,HERE,DATA
from .tasks import AUX,TEST,CAL,GRID,TYPES
from .evidence import Blocks,RECEIPT,LABELS,features,IDENTITY
from .search import DEST,fingerprint
from .models import Bank,pool,training,scores,HARD
from .net import tensor,train,predict,SEEDS
from .stats import BUDGETS,summary,contrast,temperature,stop,rejection,ci
from .bridge import BRIDGE

MAIN=("base","tight","new")
IDS=range(8)


def calibrate(cal,evals):
    # One calibration observation per source-panel at the same short budget.
    # Beyond 8 use mean panel evidence to avoid extrapolating independent certainty.
    result={}
    for name,x in evals.items():
        t=temperature(cal[name]) if name!="hard_family" else 1.
        result[name]=(x/t,t)
    return result


def observations(n,b):
    tok=pool(b.cost[...,None],n).sum(2)
    good=pool(b.good.reshape(*b.shape,1),n).sum(2)
    return dict(tokens=float(tok.mean()),usable=float(good.mean()),empty=int((good==0).sum()),groups=tok.shape[0],slots=n)


def attach(bank,control,b,networks):
    a=bank.predict(b)
    a["control"]=control.predict(b)["raw"]
    return a,tensor(b) if networks else None


def at(info,n,w,networks):
    bundle,x=info
    out=scores(bundle,n,w)
    for name,nets in networks.items():
        vals=predict(nets,x,n)
        for seed,v in zip(SEEDS,vals,strict=True):
            out[name+str(seed)]=v
        out[name]=vals.mean(0)
    if networks:
        out["hybrid"]=(out["joint"]+out["attention"]+out["raw"])/3
    return {k:v/max(1,n//8) for k,v in out.items()}


def compare_blocks(b,info,cal,w,networks,mode,arrays):
    full={}
    for n in BUDGETS if mode in MAIN else [8]:
        z=at(info,n,w,networks)
        scaled=calibrate(cal[min(n,8)],z)
        methods={}
        for name,(v,t) in scaled.items():
            arrays[f"{mode}-{n}-{name}"]=v
            s=summary(v)
            if name=="hard_family":
                for drop in ("nll","ece","brier","selective","bin_counts","pairs"):
                    s.pop(drop)
            else:
                s.update(temperature=t,unscaled=summary(z[name],False))
            methods[name]=s
        full[n]=dict(cost=observations(n,b),methods=methods)
    return full


def trajectory(arrays,mode,method,end):
    trace={}
    for n in BUDGETS:
        if n>end:
            break
        x=arrays[f"{mode}-{n}-{method}"]
        # Prefixes of disjoint groups starting at panel 0, 8, 16.
        if end==8:
            trace[n]=x
        elif n<=8:
            trace[n]=x[::8]
        else:
            v=arrays[f"{mode}-8-{method}"]
            trace[n]=v.reshape(3,8,8,8)[:,:n//8].mean(1)
    return stop(trace)


def diagnostics(b):
    out={}
    for m,name in enumerate(LABELS[:8]):
        mask=b.labels==m
        out[name]={}
        for kind in TYPES:
            take=mask&(b.kinds==kind)&b.good
            flags=b.flags[take]
            out[name][kind]=dict(valid=int(take.sum()),attempted=int((mask&(b.kinds==kind)).sum()),
                                 indicators=flags.sum(0).astype(int).tolist())
    return out


def bridge(bank,t):
    output={}
    base=Blocks(AUX,IDS,"base")
    primary=bank.predict(base)["raw"].sum(2)[:,:1]/t
    text0=base.texts.reshape(base.shape)[:,0].ravel()
    versions={}
    identity=file(BRIDGE/"lock.json")
    ensure(identity["implementation"]==digest(HERE/"bridge.py") and identity["tasks"]==digest(HERE/"tasks.py"),"bridge drift")
    ensure(identity["weights"]==file(ROOT/"catalogue/local.json")[1]["sha256"],"Smol origin")
    for filename,h in identity["weights"].items():
        ensure(digest(ROOT/"data/weights/360M"/filename)==h,"Smol artifact")
    from .tasks import SEED,spec
    expected=None
    for name in ("fp32","rounded"):
        records=[file(BRIDGE/f"{name}-{p}.json") for p in AUX]
        for p,r in zip(AUX,records,strict=True):
            ensure(r["seed"]==SEED+p and len(r["batch"])==8,"bridge layout")
            for k,a in enumerate(r["batch"]):
                ensure(0<a["output"]<=512 and all(t["content"] in a["rendered"] for t in spec(p,k,"base")[0]),"bridge content")
        rows=[a for r in records for a in r["batch"]]
        prompts_here=[a["rendered"] for a in rows]
        if expected is None:
            expected=prompts_here
        ensure(expected==prompts_here,"unmatched bridge")
        valid=np.array([a["eos"] and bool(a["text"].strip()) for a in rows])
        ensure(valid.mean()>=.95,"bridge completion")
        texts=np.array([IDENTITY.sub("[redacted]",a["text"]) if ok else "" for a,ok in zip(rows,valid,strict=True)])
        values=bank.raw.decision_function(bank.vec.transform(texts))*valid[:,None]
        z=values.reshape(4,8,8).sum(1)/t
        versions[name]=texts
        prompts=[a["rendered"] for p in AUX for a in file(direct(ROOT/f"data/pilot5-v1/0-{p}-base.json"))["answers"]]
        output[name]=dict(valid=int(valid.sum()),output_tokens=sum(a["output"] for a in rows),predicted=z.argmax(1).tolist(),hits=int((z.argmax(1)==0).sum()),
            seconds=sum(r["seconds"] for r in records),rendered_equal=sum(a["rendered"]==p for a,p in zip(rows,prompts,strict=True)),
            differs_from_gguf=int((texts!=text0).sum()))
    output["rounded_changed"]=int((versions["fp32"]!=versions["rounded"]).sum())
    output["gguf"]=dict(hits=int((primary.argmax(2)==0).sum()),predicted=primary[:,0].argmax(1).tolist())
    output["hashes"]={p.name:digest(p) for p in BRIDGE.iterdir()}
    return output


def unknown_family():
    # Leave out all Liquid family data including for calibration. Fixed raw estimator.
    ids=[0,1,2,5,6,7]
    a,_,b=training(ids)
    bank=Bank(a,b)
    cal=np.concatenate([bank.predict(Blocks(CAL,ids,e))["raw"].sum(2) for e in MAIN[:2]])
    t=temperature(cal)
    out={}
    for e in MAIN:
        known,unknown=[bank.predict(Blocks(TEST,src,e))["raw"].sum(2)/t for src in (ids,[3,4])]
        out[e]=rejection(known,unknown)
    return dict(labels=ids,temperature=t,scenarios=out)


def run(folder):
    quality=file(RECEIPT)
    search=file(DEST/"search.json")
    ensure(quality["passed"] and search["dataset"]==quality["sha256"] and search["state"]=="complete" and search["reproduced"],"gate")
    ensure(all(digest(HERE/n)==h for n,h in search["code"].items()),"code drift")
    w=search["selected"]
    a,b,c=training()
    control=Bank(a,b)
    bank=Bank(a,c,full=True)
    ensure(search["baseline"]==fingerprint(bank),"fit drift")
    data=np.concatenate([tensor(a),tensor(c)])
    networks={name:[train(data,seed,flag,folder) for seed in SEEDS]
              for name,flag in [("attention",False),("contrastive",True)]}
    print("Neural comparisons complete",flush=True)
    blocks=[attach(bank,control,Blocks(CAL,IDS,e),networks) for e in MAIN[:2]]
    cal={}
    for n in (1,2,4,8):
        z=[at(block,n,w,networks) for block in blocks]
        cal[n]={k:np.concatenate([v[k] for v in z]) for k in z[0]}
    result=dict(labels=LABELS[:8],dataset=quality["sha256"],selected=w,scenarios={},stopping={},profiles={},switches={})
    arrays={}
    for mode in (*MAIN,"fold","cool","agent"):
        panels=TEST if mode in MAIN else AUX
        b=Blocks(panels,IDS,mode)
        info=attach(bank,control,b,networks)
        result["scenarios"][mode]=compare_blocks(b,info,cal,w,networks,mode,arrays)
        if mode in MAIN:
            result["profiles"][mode]=diagnostics(b)
            result["stopping"][mode]={name:{end:trajectory(arrays,mode,name,end) for end in (8,64)}
                                        for name in ("control","raw","joint","selected","attention","hybrid")}
            z=arrays[mode+"-8-raw"]
            s=arrays[mode+"-8-specialist"]
            pair=(np.sort(np.argsort(-z,axis=-1,kind="stable")[:,:,:2],axis=-1)==HARD).all(-1)
            old=z.argmax(2)==np.arange(8)
            new=s.argmax(2)==np.arange(8)
            result["switches"][mode]=dict(triggered=int(pair.sum()),gain=int((new&~old).sum()),loss=int((old&~new).sum()))
    def get(e,name):
        return result["scenarios"][e][8]["methods"][name]["panels"]
    result["primary"]=contrast(get("new","raw"),get("new","control"))
    result["secondary"]={e:{name:contrast(get(e,name),get(e,"raw")) for name in ("control","hard_family","hierarchy",
                              "specialist","joint","selected","attention","contrastive","hybrid")} for e in MAIN}
    result["paired_aux"]={}
    for mode in ("fold","cool","agent"):
        mask=[p-24 for p in AUX]
        result["paired_aux"][mode]={k:dict(base=summary(arrays[f"base-8-{k}"][mask],False),
                other=summary(arrays[f"{mode}-8-{k}"],False)) for k in ("control","raw","joint","hybrid")}
    result["bridge"]=bridge(bank,temperature(cal[8]["raw"]))
    result["family_omission"]=unknown_family()
    for n,z in cal.items():
        arrays.update({f"cal-{n}-{k}":v for k,v in z.items()})
    np.savez_compressed(folder/"decisions.npz",**arrays)
    result["hashes"]={p.name:digest(p) for p in folder.iterdir() if p.suffix in (".npz",".safetensors")}
    save(folder/"results.json",result)
    print(result["primary"],flush=True)


if __name__=="__main__":
    folder=direct(ROOT/"runs"/f"p5-{time.time_ns()}")
    folder.mkdir()
    print(folder,flush=True)
    state=dict(git=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(),start=time.time(),
               python=platform.python_version(),torch=str(torch.__version__),device="CPU",cost=0)
    try:
        torch.set_num_threads(4)
        torch.use_deterministic_algorithms(True)
        with threadpool_limits(1,user_api="blas"):
            run(folder)
        state["status"]="complete"
    except Exception as exc:
        state.update(status="failed",reason=type(exc).__name__)
        raise
    finally:
        state["end"]=time.time()
        save(folder/"training.json",state)
