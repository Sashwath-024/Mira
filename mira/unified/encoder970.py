"""One more epoch for the 966 encoder with the study 970 coding replies."""
from . import encoder963 as en,encoder966 as e6,encoder965 as e5,bank970
from .train962 import K,target
from .bank966 import texts
CKPT=en.ENC/"tuned970.pt"
def training():
    more=[(t,target(m),s,m if target(m)==K else "") for role,split,g,s,m,tok,kind,t in texts() if split=="train" and role!="held"]
    more+=[(r[7],target(r[4]),r[2],r[4] if target(r[4])==K else "") for r in bank970.rows("train")]
    return e5.training(10000,more)
if __name__=="__main__":en.train(epochs=1,rate=2e-5,data=training,start=e6.CKPT,ckpt=CKPT)
