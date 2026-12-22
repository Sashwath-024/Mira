"""Descriptive breakdown by version exposure to the two rejection screens."""
from .screen954 import *
from . import neon952

def main():
    parts=r.inputs()
    old=r.load(net.ART,net.META)
    base=r.load(r.ART,r.REPORT)
    report=file(ROOT/"reports/conditional954.json")
    path=ex.RUN/"screen954.npz"
    ensure(digest(path)==report["screen_sha"],"gate")
    with np.load(path,allow_pickle=False) as a:
        gates=dict(original=(base["gate_w"],base["gate_b"],file(r.REPORT)["cuts"]["mixed"]),
                   expanded=(a["w"],a["b"],a["cut"]))
    ids=parts["developer"][0]
    fit,_=r.gate.partition(ids,"")
    trained=set(ids[fit,4])|{r.team.KIMI}
    prior=r.load(d.ART,d.REPORT)["ids"]
    added=set(prior[prior[:,3]=="reply",4])
    out={}
    for key in ("team_test","external","benchmark"):
        ids,x=parts[key]
        z=net.scale(x,old)
        masks=[z@w+b>=cut for w,b,cut in gates.values()]
        check=out[key]={}
        for m in sorted(set(ids[~ev.known(ids),4])):
            ix=(ids[:,4]==m)&(ids[:,5]!="")
            label="seen" if m in trained else "added" if m in added else "unseen_id"
            check.setdefault(label,{})[str(m)]=[int(ix.sum())]+[int((ix&t).sum()) for t in masks]
        for i,name in enumerate(gates,1):
            ensure(sum(a[i] for block in check.values() for a in block.values())==report[key][name]["false_accepts"],"replay")
        print(key,{k:np.sum(list(v.values()),0).tolist() for k,v in check.items()})
    p=r.load(ex.RUN/"conditional954.npz",ROOT/"reports/conditional954.json")
    for key,source in (("neon",neon952),("project",project)):
        if not source.ART.exists():continue
        data=r.load(source.ART,source.REPORT)
        ids=data["ids"]
        ensure(not np.isin(ids[:,5],prior[:,5]).any(),"prior collision")
        if key=="project":ensure(not np.isin(ids[:,2],prior[:,2]).any(),"sessions")
        out[key]=compare(ids,data["x"],old,base,p,gates,key)
        out[key]["overlapping_negative_labels"]=sorted(map(str,set(ids[:,4])&added))
        print(key,out[key])
    if "project" in out:
        ag.record(ROOT/"reports/transfer953.json",out.pop("project"))
    ag.record(ROOT/"reports/unseen954.json",out)

if __name__=="__main__":
    net.torch.set_num_threads(1)
    with threadpool_limits(1):main()
