"""Evaluate the frozen selection policy with held-out, order-conditional calibration."""
import argparse
import json
import re
from .diagnostics import profile,traces
import numpy as np
from scipy.special import softmax
from .collect import C,KIND,ROOT,digest,direct,atomic_text
from .assets import LABELS
from .read import read,ensure,forms
from .route import (POLICIES,BUDGETS,cube,random_orders,schedules,sequence,roll,
                    hard_stop,temperature)
from .stats import summary,compare,pairs
from .train import split


def held(plans,policy):
    return np.concatenate([plans[f][policy][split(f)[3]] for f in range(4)])


def cost_curve(records,order):
    seq=sequence(records,order)
    cum=seq.reshape(*seq.shape[:3],32,-1).cumsum(axis=3)
    costs={}
    for n in BUDGETS:
        costs[n]=dict(zip(["tokens","physical","input","valid_answers"],
                          cum[:,:,:,n-1].mean(axis=(0,1,2)).tolist()))
    return cum,costs


def selective(pred,cost):
    shape=pred[1].shape[:-1]
    accepted=np.zeros(shape,bool)
    chosen=np.full(shape,-1)
    stop=np.full(shape,32)
    prev=None
    for n in BUDGETS:
        prob=softmax(pred[n],axis=-1)
        top=prob.argmax(axis=-1)
        if n>=4:
            fire=(~accepted)&(top==prev)&(prob.max(-1)>=.9)
            chosen[fire]=top[fire]
            stop[fire]=n
            accepted|=fire
        prev=top
    bill=np.take_along_axis(cost[:,:,:,:,0],(stop-1)[...,None],axis=3)
    attempts=np.take_along_axis(cost[:,:,:,:,1],(stop-1)[...,None],axis=3)
    hits=(chosen==np.arange(8)[None,:,None])
    return dict(coverage=float(accepted.mean()),accuracy=float(hits[accepted].mean()) if accepted.any() else None,
                accepted_correct_per_episode=float(hits.mean()),calls=float(stop.mean()),tokens=float(bill.mean()),
                physical=float(attempts.mean()),by_source=accepted.mean(axis=(0,2)).tolist(),
                distribution={n:float(((stop==n)&accepted).mean()) for n in BUDGETS if n>=4})


def by_budget(x,cost,order,cap):
    selected=hard_stop(sequence(cost,order).sum(4)[...,0],cap)
    seq=sequence(x,order).sum(4)
    logits=(seq*selected[...,None]).sum(3)
    spend=(sequence(cost,order).sum(4)[...,0]*selected).sum(3)
    attempts=(sequence(cost,order).sum(4)[...,1]*selected).sum(3)
    ensure(spend.max()<=cap,"budget overrun")
    return dict(accuracy=summary(logits)["accuracy"],calls=float(2*selected.sum(3).mean()),
                physical=float(attempts.mean()),unused=float(cap-spend.mean()),tokens=float(spend.mean()),maximum=int(spend.max()),panels=summary(logits)["panels"])


def held_view(array):
    return np.concatenate([array[i,split(i)[3]] for i in range(4)])


def environment(rows,keys,model):
    native=cube(keys,"native")
    output={}
    for e in ("repeat","shift","plain","cpu"):
        idx={"repeat":range(16),"shift":range(16),"plain":range(0,16,4),"cpu":[0]}[e]
        old=native[list(idx),:,:,0,0]
        new=native[list(idx),:,:,1,0] if e=="repeat" else cube(keys,e)
        pair=np.stack([old,new],axis=-1)
        records=np.array([rows[k]["ok"] for k in keys])
        ok=records[pair].all(-1)
        change={name:[] for name in ["text","format","normalized","rendered"]}
        for a,b in pair[ok]:
            first,second=rows[keys[a]],rows[keys[b]]
            for name in change:
                if name in ("text","rendered"):
                    diff=first[name]!=second[name]
                else:
                    diff=forms(first["text"])[name]!=forms(second["text"])[name]
                change[name].append(diff)
        out=dict(calibration="raw logits, diagnostic only",
                 common_calls=int(ok.all(1).sum()),common_by_panel=ok.all(1).sum(-1).tolist(),
                 empty_native=int((~records[old].any(-1)).sum()),
                 empty_shifted=int((~records[new].any(-1)).sum()),
                 empty_matched=int((~ok.any(-1)).sum()),joint_valid=int(ok.sum()),attempted=int(ok.size),
                 change_fraction={k:float(np.mean(v)) if v else None for k,v in change.items()},
                 support_by_source=ok.sum((0,2)).tolist(),methods={})
        for name,x in model.items():
            def pull(ids):
                return np.stack([x[p//4,ids[j]] for j,p in enumerate(idx)])
            u,v=pull(old),pull(new)
            actual=np.arange(8)[None,:,None]
            def win(q):
                return (q.argmax(-1)==actual)&ok
            supported=ok.any(-1)
            def conditional(q):
                return float((((q*ok[...,None]).sum(2).argmax(-1)==actual[:,:,0])&supported).sum()/max(1,supported.sum()))
            def common(q):
                mask=ok.all(1)
                keep=mask.any(-1)
                if not keep.any():
                    return None
                totals=(q*mask[:,None,:,None]).sum(2)
                return float((totals[keep].argmax(-1)==np.arange(8)).mean())
            out["methods"][name]=dict(common_native=common(u),common_shifted=common(v),supported_native=conditional(u),supported_shifted=conditional(v),native=summary(u.sum(2,keepdims=True)),
                shifted=summary(v.sum(2,keepdims=True)),matched_native=summary((u*ok[...,None]).sum(2,keepdims=True)),
                matched_shifted=summary((v*ok[...,None]).sum(2,keepdims=True)),
                native_single=float(win(u).sum()/max(1,ok.sum())),shifted_single=float(win(v).sum()/max(1,ok.sum())))
        output[e]=out
    return output


def evaluate(folder):
    meta=json.loads(direct(folder/"training.json").read_text())
    ensure(meta["status"]=="complete","incomplete training")
    rows,audit,_=read()
    ensure(meta["audit"]==json.loads(json.dumps(audit)),"audit drift")
    for name,h in meta["hashes"].items():
        ensure(re.fullmatch("[A-Za-z0-9.-]+",name) and digest(folder/name)==h,"artifact drift")
    keys=sorted(rows)
    ids=cube(keys,"native")
    with np.load(folder/"logits.npz",allow_pickle=False) as archive:
        model={k:archive[k] for k in archive.files}
    native={k:v[:,ids] for k,v in model.items()}
    cost=np.array([[rows[k][field] for field in ("tokens","attempts","input","ok")] for k in keys])[ids]
    ensure(not audit["token_guard"] or cost[...,0].sum(-1).max()<=C["pair_reserve"],"reserve")
    plans,utility=schedules(native["fusion"],random_orders())
    report=dict(meta=meta,labels=LABELS,utility=utility,policies={},
                environments=environment(rows,keys,model),
                search="disabled" if not audit["quality"] else "requires independent reproduction")
    report["diagnostics"]=profile(rows,keys,ids,{k:held_view(x) for k,x in native.items()},utility)
    records={}
    for policy in POLICIES:
        order=held(plans,policy)
        ensure(np.all(np.sort(order,axis=-1)==np.arange(16)),"invalid trajectory")
        records[policy]=order
        cum,costs=cost_curve(cost,order)
        out=report["policies"][policy]=dict(costs=costs,methods={})
        for name,x in native.items():
            pred,temps=roll(x,plans,policy)
            methods=out["methods"][name]={}
            for n,values in pred.items():
                s=summary(values)
                if name=="fusion":
                    s.update(pairs=pairs(values),temperatures=temps[n],
                             restricted_original_five=summary(values[:,:5,:,:5])["accuracy"])
                    records[f"{policy}-{n}"]=values
                    raw=values*np.repeat(temps[n],4)[:,None,None,None]
                    s["uncalibrated"]={k:v for k,v in summary(raw).items() if k in ("ece","nll","brier")}
                methods[n]=s
            if name=="fusion":
                out["stop"]=selective(pred,cum)
                if policy=="targeted":
                    trace,report["trajectory"]=traces(order,pred,cum)
                    ensure(report["trajectory"]["selected"]==out["stop"]["coverage"]*128,"stop mismatch")
                    path=direct(folder/"decisions.json")
                    value=json.dumps(trace)
                    if path.exists():
                        ensure(path.read_text()==value,"trajectory drift")
                    else:
                        atomic_text(path,value)
                    report["decision_hash"]=digest(path)
                if audit["token_guard"]:
                    out["hard"]={cap:by_budget(held_view(x),cost,order,cap) for cap in C["hard_caps"]}
                diagnostics=held_view(x)
                out["type_accuracy"]={name:summary(diagnostics[:,:,i].sum(3))["accuracy"]
                                       for i,name in enumerate(KIND)}
    def entry(policy,n):
        return report["policies"][policy]["methods"]["fusion"][n]
    a,b=entry("targeted",8),entry("fixed",8)
    tests=[compare(a["panels"],b["panels"]),
           compare(a["pairs"]["1-2"]["panels"],b["pairs"]["1-2"]["panels"])]
    u,v=sorted(tests,key=lambda x:x["p"])
    u["holm"]=min(1.,2*u["p"])
    v["holm"]=max(v["p"],u["holm"])
    report["tests"]=dict(all=tests[0],small_qwen=tests[1])
    report["plateau"]={f"{i}-{j}":compare(entry("random",j)["panels"],entry("random",i)["panels"])
                        for i,j in [(8,16),(16,24),(24,32)]}
    ensure(len({round(entry(p,32)["accuracy"],10) for p in POLICIES})==1,"terminal mismatch")
    replay=direct(folder/"replay.npz")
    if replay.exists():
        with np.load(replay,allow_pickle=False) as saved:
            ensure(all(np.array_equal(saved[k],v) for k,v in records.items()),"changed trajectory")
    else:
        with replay.open("xb") as f:
            np.savez_compressed(f,**records)
    report["replay_hash"]=digest(replay)
    path=direct(folder/"report.json")
    value=json.dumps(report,indent=2)
    if path.exists():
        ensure(path.read_text()==value,"report drift")
    else:
        atomic_text(path,value)
    print(report["tests"])


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("run")
    name=parser.parse_args().run
    if not re.fullmatch("p4-[0-9]+",name):
        raise ValueError("invalid directory")
    evaluate(direct(ROOT/"runs"/name))
