"""Ask mode, third version: the 975 rules with more lists and more measurements per list.

    python -m mira.ask.decide977 tune  pool977.npz    choose and store the cut-offs (cross-validated)
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
import json,sys,zlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from . import decide975 as d,screen973 as q

HERE=Path(__file__).parent;CUTS=HERE/"cuts977.json"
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

if __name__=="__main__":tune(sys.argv[2])
