"""Study 975 development lists: reference file, spent 974 tests, research runs, half of ModelTrace, and made-up random lists.

    python -m mira.ask.pool975 dubias modeltrace pool.npz        (about 40 seconds; the output holds raw lists, keep it out of git)
"""
import json,re,sys
from pathlib import Path
import numpy as np
from . import extra975 as x,screen973 as q,test974 as t

B="research/generic-refinement-20261001/source/research/reports/generic-refinement-20261001/prospective-v2/"
A="research/sequence-generalization-20260930/source/research/reports/"
RESEARCH=[("30402cf7",B+"samples.jsonl"),("30402cf7",B+"supplemental-samples.jsonl"),("83a80836",A+"astra-sol-separation/paired-low-01/samples.jsonl"),
    ("83a80836",A+"sequence-generalization/20260930/prospective/samples.jsonl")]

def collect(dubias,trace):
    """Rows of (model, prompt setting, route, thinking level, source, list), each list once."""
    rows=[];seen=set()
    def add(*r):
        if tuple(r[-1]) not in seen:seen.add(tuple(r[-1]));rows.append(r)
    for l in (Path(dubias)/t.REF).read_text(encoding="utf-8").splitlines():
        r=json.loads(l);m="gpt-6.1-sol" if str(r["request"]["model"]).endswith("gpt-6.1-sol") else r["model"]["id"]
        for v in r["samples"]:
            env=re.match(r"environment-\d+",v["condition"]);a=t.usable(v["text"],v["expected_count"])
            if env and a:add(m,env.group(),r["source"]["channel"],str(r["request"].get("reasoning_effort")),"ref",a)
    for (m,b,c),v in t.retired(dubias).items():
        for a in v:add(m,c,b,"?","old",a)
    for (m,e,g),v in t.held(dubias).items():
        for a in v:add(m,g,"held",e,"held",a)
    for commit,f in RESEARCH:
        for l in filter(None,t.git(dubias,"show",f"{commit}:{f}").split("\n")):
            r=json.loads(l)
            if r["status"]=="accepted" and (a:=t.usable(r["text"],r["expected_count"])):add(t.label(r["model"]),r["round_id"],"research"+commit,"low","res",a)
    for (m,e,c),v in x.modeltrace(trace,seen,"dev").items():
        for a in v:add(m,c,"modeltrace",e,"mt",a)
    g=np.random.default_rng(975)
    for i in range(240):
        n=int(g.integers(218,334))
        add("random-repeat",f"syn-{i%12}","syn","None","syn",g.integers(1,q.TOP+1,n).tolist())
        add("random-distinct",f"syn-{i%12}","syn","None","syn",(g.permutation(q.TOP)[:n]+1).tolist())
    return rows

if __name__=="__main__":
    rows=collect(*sys.argv[1:3]);X=np.array([q.features(r[-1]) for r in rows])
    np.savez(sys.argv[3],X=X,**{k:np.array([q.TWINS.get(r[i],r[i]) if k=="model" else r[i] for r in rows]) for i,k in enumerate(("model","env","route","effort","source"))})
    print(X.shape)
