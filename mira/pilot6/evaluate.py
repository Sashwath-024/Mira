"""Frozen, offline assessment. First score decision uses no assessment information."""
import time,platform,subprocess,json
from importlib.metadata import version
import numpy as np
import torch
from scipy.special import softmax
from threadpoolctl import threadpool_limits
from .collect import ROOT,direct,digest,file,save,ensure,LABELS,HERE,MODELS
from .tasks import FIT,DEV,CAL,TEST,MATCH,AUX
from .data import Rows,REPORT,IDENTITY
from .models import Bank,embeddings
from .policy import learn,score,select,aggregate
from .stats import metrics,temperature,primary,rejection,transitions,stop
from .bridge import VERSIONS,OUT as BRIDGE,PIN

IDS=range(10)
METHODS=("fixed","weighted","selected_raw","challenge","global","adaptive","bge","attention","reliable_attn",
         "contrastive","hybrid","challenge_hybrid")
MODES=("blind","base","old","fold","cool","words")


def bundle(bank,b,tab):
    x=bank.raw(b)
    paths,order=score(x,b.kind,tab)
    out={}
    for n in (4,8):
        out[n]={name:v[:,:,n-1] for name,v in paths.items()}
    for policy in ("fixed","challenge"):
        side=bank.side(b,order[policy],tab)
        for n in (4,8):
            row=out[n]
            if policy=="fixed":
                row.update(side[n])
                row["hybrid"]=(row["fixed"]+row["attention"]+row["bge"])/3
            else:
                for name in ("distance","attention","bge","reliable_attn"):
                    row["challenge_"+name]=side[n][name]
                row["challenge_hybrid"]=(row["challenge"]+row["challenge_reliable_attn"]+row["challenge_bge"])/3
    return out,order,x


def group(x,size):
    keep=len(x)//size
    return x[:keep*size].reshape(keep,size,*x.shape[1:]).mean(1)


def cost(b,order,n):
    count=min(8,n)
    ids=order[:,:,:count]
    tokens=select(b.cost,ids).sum(2)
    valid=select(b.good.reshape(b.shape),ids).sum(2)
    g=max(1,n//8)
    return dict(tokens=float(group(tokens,g).mean()*g),valid=float(group(valid,g).mean()*g),
                no_evidence=int((group(valid,g)==0).sum()),slots=n)


def veto_loo(x,types,order,tab,policy):
    values=select(x,order)
    if policy=="fixed":
        return values.sum(2,keepdims=True)-values
    kind=select(types,order)
    out=np.zeros_like(values)
    for p,m in np.ndindex(x.shape[:2]):
        for k in range(8):
            mask=np.arange(8)!=k
            out[p,m,k]=aggregate(values[p,m,mask],kind[p,m,mask],tab)
    return out


def decisions(b,raw,order,x,temps,tab,records,e):
    out={}
    for n in ([4,8,16,32,64] if e=="blind" else [4,8]):
        g=max(1,n//8)
        z=min(8,n)
        item=out[n]=dict(methods={},costs={k:cost(b,ids,n) for k,ids in order.items()})
        for name,y in raw[z].items():
            if name.endswith("distance"):
                continue
            t=temps[z][name]
            value=group(y,g)/t
            records[f"{e}-{n}-{name}"]=value
            m=metrics(value)
            if name in METHODS:
                m["temperature"]=t
                m["unscaled"]={k:v for k,v in metrics(value*t).items() if k in ("nll","ece","brier")}
            else:
                m={k:v for k,v in m.items() if k in ("accuracy","macro_f1","worst","ece","panels")}
            item["methods"][name]=m
    stop_report={}
    for name in ("fixed","challenge"):
        def get(n,method):
            return records[f"{e}-{n}-{method}"]
        attn="attention" if name=="fixed" else "challenge_attention"
        opposite="weighted" if name=="fixed" else "selected_raw"
        loo=veto_loo(x,b.kind,order[name],tab,name)
        args=(get(4,name),get(8,name),get(8,opposite),get(8,attn),loo)
        stop_report[name]=dict(persistent=stop(*args,False),veto=stop(*args,True),
                               revisions=transitions(get(4,name),get(8,name)))
    stop_report["reweight_same_order"]=transitions(get(8,"selected_raw"),get(8,"challenge"))
    stop_report["against_fixed"]=transitions(get(8,"fixed"),get(8,"challenge"))
    return out,stop_report


def bridge(bank):
    lock=file(BRIDGE/"lock.json")
    ensure(lock["implementation"]==digest(HERE/"bridge.py") and lock["reader"]==PIN and
           lock["gguf"]==MODELS[0] and lock["source"]==file(ROOT/"catalogue/local.json")[1],"bridge lock")
    cfg=file(ROOT/"data/weights/360M/config.json")
    ensure((cfg["eos_token_id"],cfg["hidden_size"],cfg["num_hidden_layers"],cfg["tie_word_embeddings"],
            cfg["num_attention_heads"],cfg["num_key_value_heads"])==(2,960,32,True,15,5),"geometry")
    result={}
    texts={}
    for e in VERSIONS:
        blocks=[file(BRIDGE/f"{e}-{p}.json") for p in AUX]
        ensure(all(len(v["batch"])==10 for v in blocks),"bridge count")
        seq=[x for v in blocks for x in v["batch"]]
        ensure(all(0<x["output"]<=512 for x in seq),"bridge output")
        text=[IDENTITY.sub("[redacted]",x["text"]) if x["eos"] and x["text"].strip() else "" for x in seq]
        valid=np.array([bool(t) for t in text])
        z=bank.linear.decision_function(bank.vec.transform(text))*valid[:,None]
        pred=z.reshape(4,10,10)[:,:8].sum(1).argmax(1)
        texts[e]=text
        result[e]=dict(valid=int(valid.sum()),pred=pred.tolist(),hits=int((pred==0).sum()),
                       tokens=sum(x["output"] for x in seq),seconds=sum(b["seconds"] for b in blocks))
    for i,j in (("llama","dequant"),("native","rounded"),("native","dequant")):
        pairs=[(a,b) for a,b in zip(texts[i],texts[j]) if a and b]
        result[i+"-"+j]=dict(matched=len(pairs),different=sum(a!=b for a,b in pairs))
    result["files"]={p.name:digest(p) for p in BRIDGE.iterdir()}
    return result


def guard(result):
    p=result["primary"]
    def at(e,k):
        return result["scenarios"][e][8]["methods"][k]
    a,b=at("blind","challenge"),at("blind","fixed")
    x,y=[v["selective"]["0.9"] for v in (a,b)]
    def worst(k):
        return min(at(e,k)["accuracy"] for e in MODES)
    def fa(k):
        return np.array(result["unknown"][8][k]["rules"]["confidence"]["false_accept"])
    return dict(quality=result["quality_pass"],gain=p["delta"]>=.10,positive_interval=p["interval"][0]>0,
                significant=p["p"]<.05,precision=a["precision"][1]>=.75,
                source_regression=min(np.array(a["recall"])-np.array(b["recall"]))>=-.05000001,
                accuracy=a["accuracy"]>=b["accuracy"]-.02000001,
                worst_environment=worst("challenge")>=worst("fixed")-.02000001,
                confidence=x["wrong"]<=y["wrong"] and abs(x["coverage"]-y["coverage"])<=.05000001,
                unknown=bool(np.all(fa("challenge")<=fa("fixed"))))


def run(folder):
    quality=file(REPORT)
    result=dict(dataset=quality["sha256"],quality_pass=quality["passed"],labels=LABELS,scenarios={},stopping={},unknown={})
    a,b=[Rows(FIT,IDS,e) for e in ("base","tight")]
    dev=[Rows(DEV,IDS,e) for e in ("base","tight")]
    cal=[Rows(CAL,IDS,e) for e in ("base","tight")]
    tests={e:Rows(TEST if e=="blind" else MATCH if e in ("old","base") else AUX,IDS,e) for e in MODES}
    unknown=Rows(TEST,[10,11],"blind")
    # Frozen pointwise encoder. Deduplicate strings within each split for CPU efficiency.
    for blocks in ([a,b],cal,list(tests.values()),[unknown]):
        x=embeddings(np.concatenate([q.text for q in blocks]))
        for q,z in zip(blocks,np.split(x,np.cumsum([len(q.text) for q in blocks])[:-1]),strict=True):
            q.embedding=z
        print("Encoded",len(x),flush=True)
    bank=Bank(a,b,folder)
    tab=learn([(bank.raw(q),q.kind) for q in dev])
    records=dict(tab)
    cs=[bundle(bank,q,tab)[0] for q in cal]
    cal_scores={n:{k:np.concatenate([q[n][k] for q in cs]) for k in cs[0][n]} for n in (4,8)}
    temps={n:{k:temperature(v) for k,v in values.items() if not k.endswith("distance")} for n,values in cal_scores.items()}
    result["temperatures"]=temps
    for n,v in cal_scores.items():
        records.update({f"cal-{n}-{name}":y for name,y in v.items()})
    for e,q in tests.items():
        raw,order,x=bundle(bank,q,tab)
        result["scenarios"][e],result["stopping"][e]=decisions(q,raw,order,x,temps,tab,records,e)
        records[e+"-single"]=x
        records[e+"-types"]=q.kind
        records.update({e+"-order-"+k:z for k,z in order.items()})
        if e=="blind":
            known=raw
        print("Scored",e,flush=True)
    result["primary"]=primary(records["blind-8-challenge"],records["blind-8-fixed"])
    ensure(np.all(unknown.y==-1),"unknown labels")
    unc,uo,_=bundle(bank,unknown,tab)
    for n in (4,8):
        result["unknown"][n]={}
        for name in ("fixed","challenge","attention","hybrid","bge","challenge_hybrid"):
            distance="challenge_distance" if name.startswith("challenge") else "distance"
            values=[v[n][name] for v in (cal_scores,known,unc)]
            dist=[v[n][distance] for v in (cal_scores,known,unc)]
            records[f"unknown-{n}-{name}"]=values[-1]
            records[f"known-{n}-{distance}"]=dist[1]
            records[f"unknown-{n}-{distance}"]=dist[2]
            result["unknown"][n][name]=rejection(*values,temps[n][name],dist)
    result["bridge"]=bridge(bank)
    result["criteria"]={k:bool(v) for k,v in guard(result).items()}
    result["eligible_for_replication"]=all(result["criteria"].values())
    for mode in ("base","old","fold","cool","words"):
        reference="blind" if mode=="base" else "base"
        indices=[tests[reference].panels.index(p) for p in tests[mode].panels]
        result.setdefault("matched",{})[mode]=dict(reference=reference,accuracy={
            k:metrics(records[f"{reference}-8-{k}"][indices])["accuracy"] for k in METHODS})
    np.savez_compressed(folder/"decisions.npz",**records)
    result["hashes"]={p.name:digest(p) for p in folder.iterdir() if p.suffix in (".npz",".safetensors")}
    save(folder/"results.json",result)
    print(result["primary"],result["criteria"],flush=True)


if __name__=="__main__":
    folder=direct(ROOT/"runs"/f"p6-{time.time_ns()}")
    folder.mkdir()
    print(folder,flush=True)
    state=dict(start=time.time(),python=platform.python_version(),cpu=time.process_time(),cost=0,
        versions={k:version(k) for k in ("torch","scikit-learn","scipy","numpy","transformers")},
        git=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip())
    try:
        torch.set_num_threads(4)
        torch.use_deterministic_algorithms(True)
        with threadpool_limits(1,user_api="blas"):
            run(folder)
        state["status"]="complete"
    except Exception as exc:
        state.update(status="failed",error=type(exc).__name__)
        raise
    finally:
        state.update(end=time.time(),cpu_s=time.process_time()-state["cpu"])
        save(folder/"training.json",state)
