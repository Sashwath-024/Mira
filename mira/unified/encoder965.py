"""Continue the 963 encoder on coding replies, team coding turns and a balanced sample of its earlier data."""
import gzip,json
from collections import Counter
import numpy as np
from . import encoder963 as en
from .train962 import K,target,HELD,r
from .bank965 import texts
CKPT=en.ENC/"tuned965.pt"

def training(keep=14000,more=()):
    old,w=en.training();rng=np.random.default_rng(965)
    ix=rng.choice(len(old),keep,replace=False,p=w/w.sum());rows=[old[i] for i in ix]
    rows+=[(t,target(m),"trace",o) for role,s,o,_,m,_,_,t in texts() if s=="train" and role!="held"]
    ids,_=r.inputs()["team_train"]
    with gzip.open(en.RAW/"text-team949.json.gz","rt",encoding="utf-8") as f:team=json.load(f)
    rows+=[(team[i[5]],target(i[4]),"team","") for i in ids if i[5] in team and not str(i[4]).startswith(HELD)]
    rows+=list(more)
    n=Counter((y,s,g) for _,y,s,g in rows);share={k:min(1.,(v/40)**.5) for k,v in n.items()};tot=Counter()
    for (y,s,g),v in share.items():tot[y]+=v
    w=np.array([share[y,s,g]/(tot[y]*n[y,s,g])*(6 if y==K else 1) for _,y,s,g in rows])
    print(Counter(a[2] for a in rows),flush=True)
    return rows,(w/w.mean()).clip(0,6)
if __name__=="__main__":en.train(epochs=2,rate=3e-5,data=training,start=en.CKPT,ckpt=CKPT)
