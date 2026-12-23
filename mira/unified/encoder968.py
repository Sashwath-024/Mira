"""One more epoch for the 966 encoder with unlisted replies from many makers."""
from . import encoder963 as en,encoder966 as e6,encoder965 as e5
from .train962 import K,target
from .bank962 import OUT,load
from .bank966 import texts
CKPT=en.ENC/"tuned968.pt"
def training(cap=150):
    more=[(t,target(m),s,m if target(m)==K else "") for role,split,g,s,m,tok,kind,t in texts() if split=="train" and role!="held"]
    for p in sorted(OUT.glob("makertrain_*.jsonl.gz")):more+=[(r[3],K,"speech",p.name[11:-9]) for r in load(p)[:cap]]
    return e5.training(10000,more)
if __name__=="__main__":en.train(epochs=1,rate=2e-5,data=training,start=e6.CKPT,ckpt=CKPT)
