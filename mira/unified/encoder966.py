"""Continue the 965 encoder with the balanced agent replies."""
from . import encoder963 as en,encoder965 as e5
from .train962 import K,target
from .bank966 import texts
CKPT=en.ENC/"tuned966.pt"
def training():
    return e5.training(10000,[(t,target(m),s,m if target(m)==K else "") for role,split,g,s,m,tok,kind,t in texts() if split=="train" and role!="held"])
if __name__=="__main__":en.train(epochs=2,rate=3e-5,data=training,start=e5.CKPT,ckpt=CKPT)
