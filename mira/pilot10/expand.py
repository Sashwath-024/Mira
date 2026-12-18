"""Eleven-candidate feasibility. Frozen parameters, final answers only."""
from collections import Counter
import hashlib,json,re
import numpy as np
from threadpoolctl import threadpool_limits
from mira.pilot8.features import compare as original
from mira.pilot8.tasks import GRID
from mira.pilot2.assets import check
from . import oss,qwen
from .oss import (PANELS,DRAWS,path,bank,OSS,PATH,SRC,design,slots)
from .collect import ROOT,ALL,OUT,file,save,ensure,digest,direct,valid,chat,key,CAP
from .evaluate import scores,model,MASK,verified_index,library,RESULT
from .gallery import compare

EXPANDED=ROOT/"reports/pilot10-open.json"
EXTRA=re.compile(MASK.pattern+r"|\b(?:gpt[- ]?oss|qwen3(?:[.]5)?|4b|gpt|openai|chatgpt|20b|oss20b)\b",re.I)


def clean(t):
    return EXTRA.sub("[redacted]",t)


def validate(module):
    PATH,SRC,design,path,bank=module.PATH,module.SRC,module.design,module.path,module.bank
    OSS=oss.OSS if module is oss else qwen.DEST
    check(PATH,SRC["sha256"])
    meta=file(OSS/"lock.json")
    identity=file(OSS/"identity.json")
    ensure(meta["files"]==design() and meta["source"]==identity["source"]==SRC and
           identity["build"]=="b13171-88405c1af" and identity["template"],"deployment")
    ensure(file(OSS/"screen.json")["passed"] and file(OSS/"bank.json")==bank(),"bank")
    groups={}
    times={}
    hashes={}
    sessions={}
    for r in DRAWS:
        c=groups[str(r)]=Counter()
        times[r]=[]
        for p in PANELS:
            f=path(p,r)
            hashes[f.name]=digest(f)
            a=file(f)
            ensure((a["p"],a["r"])==(p,r) and len(a["rows"])==4 and sessions.setdefault(a["session"],r)==r,"roles")
            for k,v in zip(slots(p),a["rows"],strict=True):
                ok=valid(v,chat(p,k),key(p,k,r),.7,CAP)
                times[r].append(v["started"])
                c.update(valid=int(ok),input=v["input"],generated_including_reasoning=v["output"],
                         visible_chars=len(v["text"]),masked=int(bool(EXTRA.search(v["text"]))))
                c[v["stop"]]+=1
    ensure(max(times[0]+times[1])<min(times[5]),"order")
    save(ROOT/f"data/pilot10-{module.SRC['label']}-index.json",hashes)
    return dict(counts=groups,passed=len(sessions)==3 and all(c["valid"]>=61 for c in groups.values()),sessions=len(sessions),
                dataset=hashlib.sha256(json.dumps(hashes,sort_keys=True).encode()).hexdigest())


def read_oss(p,r,module=oss):
    path=module.path
    return [clean(v["text"]) if valid(v,chat(p,k),key(p,k,r),.7,CAP) else ""
            for k,v in zip(slots(p),file(path(p,r))["rows"],strict=True)]


def refs(h,p,modules=(oss,)):
    a=library(h,p)[:,:,slots(p)]
    return np.concatenate([np.vectorize(clean,otypes=[object])(a),np.array([[read_oss(p,r,module) for r in (0,1)] for module in modules],object)])


def compute(modules):
    size=10+len(modules)
    h=verified_index()
    m=model()
    index=file(ROOT/"data/pilot10-index.json")
    ensure(hashlib.sha256(json.dumps(index,sort_keys=True).encode()).hexdigest()==file(RESULT)["dataset"],"local")
    out=[]
    for p in PANELS:
        a=refs(h,p,modules)
        queries=[]
        for j in range(12):
            f=direct(OUT/f"{j}-{p}.json")
            ensure(digest(f)==index[f.name],"probe")
            rows=file(f)["rows"]
            queries.append([clean(rows[k]["text"]) if valid(rows[k],chat(p,k),key(p,k,5),.7,CAP) else "" for k in slots(p)])
        for i,module in enumerate(modules):
            queries.insert(10+i,read_oss(p,5,module))
        q=np.array(queries,object)
        ten,eleven=[],[]
        for i,k in enumerate(slots(p)):
            task=GRID[p][k]
            old=scores(original(a[:10,:,i],q[:,i],task),m)
            np.testing.assert_allclose(old,scores(compare(a[:10,:,i],q[:,i],task),m),atol=1e-10)
            ten.append(old)
            eleven.append(scores(compare(a[:,:,i],q[:,i],task),m))
        out.append((np.cumsum(ten,axis=0),np.cumsum(eleven,axis=0),np.cumsum(q!="",axis=1).T))
    rows={}
    labels=[s["label"] for s in ALL[:10]]+[module.SRC["label"] for module in modules]
    for n in range(1,5):
        before,after,count=[np.stack([a[j][n-1] for a in out]) for j in range(3)]
        pred=np.where(count>0,after.argmax(-1),size)
        hit=pred[:,:size]==np.arange(size)
        rows[str(n)]=dict(correct=int(hit.sum()),by_source=hit.sum(0).tolist(),
            original_correct=int(((before[:,:10].argmax(-1)==np.arange(10))&(count[:,:10]>0)).sum()),
            original_after=int(hit[:,:10].sum()),empty=int((count==0).sum()),
            stress_to_new=[(pred[:,size:]==j).sum(0).tolist() for j in range(10,size)],
            known_to_new=[int((pred[:,:10]==j).sum()) for j in range(10,size)],
            confusion=np.eye(size+1,dtype=int)[pred].sum(0).tolist())
    return dict(labels=labels,confusion_rows=labels+[s["label"] for s in ALL[10:]],
                confusion_columns=labels+["empty"],budgets=rows)


if __name__=="__main__":
    import sys
    for mode in sys.argv[1:] or ("open","qwen","both"):
        modules={"open":[oss],"qwen":[qwen],"both":[oss,qwen]}[mode]
        result={module.SRC["label"]:validate(module) for module in modules}
        with threadpool_limits(limits=1):
            a=compute(modules)
            ensure(a==compute(modules),"replay")
        result.update(a)
        save(ROOT/f"reports/pilot10-{mode}.json",result)
        print(mode,a["budgets"]["4"]["by_source"])
