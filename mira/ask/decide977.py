"""Ask mode, third version: the 975 rules with more lists and more measurements per list.

    python -m mira.ask.decide977 tune  pool977.npz    choose and store the cut-offs (cross-validated)
    python -m mira.ask.decide977 build pool977.npz    fit on every list and write the browser copy
    python -m mira.ask.decide977 name  lists.txt      one list per line
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
import json,sys,zlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from . import decide975 as d,screen973 as q
from .pool977 import features

HERE=Path(__file__).parent;CUTS=HERE/"cuts977.json";MODEL=HERE/"page/model.json"
OLD=("ref","old","held","res","mt","syn");NEW=("mt2","ar","hx","cs","pr")

def work(job):
    """One source, prompt fold and quarter of the unlisted models, all absent from training."""
    source,e,g=job;D=d.D;m=D["model"];kind=np.array([d.who(a) for a in m]);fold=np.array([zlib.crc32(a.encode())%6 for a in D["env"]])
    out=np.isin(kind,["older","other company"]);away=out&np.array([q.fold(a if q.company(a) in q.OURS else q.company(a))==g for a in m])
    te=np.flatnonzero((D["source"]==source)&(fold==e)&(away|~out));tr=(fold!=e)&~away
    if source in ("held","old"):tr&=D["source"]!=source
    if not len(te):return []
    names,W,b,table=d.fit(D["X"][tr],m[tr],D["effort"][tr]);s=np.zeros((len(m),len(names)));s[te]=D["X"][te]@W+b
    return [(k,key[0],key[1],d.measure(names,s[ix].mean(0),table)) for k in (1,2,3) for key,ix in d.groups(te,k)]

def tune(path):
    with ProcessPoolExecutor(4,initializer=d.init,initargs=(path,)) as p:R=[r for v in p.map(work,[(s,e,g) for s in OLD+NEW if s!="res" for e in range(6) for g in range(4)]) for r in v]
    out={k:d.choose([r[1:] for r in R if r[0]==k],a) for k,a in d.AIMS.items()};CUTS.write_text(json.dumps(out,indent=1)+"\n");print(json.dumps(out,indent=1))

def build(path):
    d.init(path);names,W,b,table=d.fit(d.D["X"],d.D["model"],d.D["effort"]);cuts={k:dict(name=c["name"],company=c["company"]) for k,c in json.loads(CUTS.read_text()).items()}
    MODEL.write_text(json.dumps(dict(source="Dubias (567fb2bf8c38), ModelTrace (9dfc8ae9e6a1) and Chanshui (114d197), all MIT",models=names.tolist(),bias=np.round(b,3).tolist(),
        weights=np.round(W,2).tolist(),table=np.round(table,1).tolist(),cuts=cuts,listed=sorted(d.LISTED),rule=dict(gap=d.GAP,ratio=d.RATIO,spread=d.SPREAD,random=d.RANDOM,most=d.MOST)),separators=(",",":")))
    print(MODEL.stat().st_size,"bytes",len(names),"models",W.shape[0],"measurements")

def name(texts):
    p=json.loads(MODEL.read_text());lists=[a for a in (q.numbers(t)[:300] for t in texts) if len(a)>=165]
    if not lists:return "too short",[],{}
    s=(np.array([features(a) for a in lists])@np.array(p["weights"])+p["bias"]).mean(0);m=d.measure(np.array(p["models"]),s,np.array(p["table"]));c=p["cuts"][str(min(len(lists),3))]
    return *d.answer(m,c["name"],c["company"]),m

if __name__=="__main__":
    if sys.argv[1]=="name":
        with open(sys.argv[2],encoding="utf-8") as f:print(*name([l for l in f if l.strip() and l[0]!="#"]))
    else:dict(tune=tune,build=build)[sys.argv[1]](sys.argv[2])
