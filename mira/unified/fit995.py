"""Encoder, version networks and company networks on the form chosen in study 995. See research/study995.md."""
import json,sys
from collections import Counter
import numpy as np
from . import encoder963 as en,encoder993 as e3,encoder994 as e4,train962 as t,net990 as n0,form995 as f5
from .train962 import K,NG,torch,DEV
CKPT=en.ENC/"tuned995.pt";STATE=f5.OUT/"state995.pt";ART=t.ex.RUN/"model995.npz";COMPANY=f5.OUT/"company995.npz";BANK="training";rows=f5.rows
def form():return json.loads(f5.REPORT.read_text(encoding="utf-8"))["chosen"]

def data():
    f=f5.FORM[form()];R,w,c=e4.data();return [(f(r[0]),*r[1:]) for r in R],w,c

def version():
    """The usual linear model and three networks, on the encoder's rows. Undated rows teach no version."""
    R,_,_=rows();y=np.array([r[1] for r in R]);src=np.array([f"{r[2].split(':')[0]}/{r[3] if r[1]==K else ''}" for r in R]);m=y>=0;x=f5.bank(BANK,form(),[r[0] for r in R])[m];y,src=y[m],src[m]
    n=Counter(zip(y.tolist(),src.tolist()));share={k:min(1.,v/40) for k,v in n.items()};tot=Counter()
    for (j,_),v in share.items():tot[j]+=v
    w=np.array([share[j,s]/(tot[j]*n[j,s]) for j,s in zip(y.tolist(),src.tolist())]);w[y==K]*=6;w=(w/w.mean()).clip(0,20)
    X=torch.from_numpy(x).to(DEV);S=X[:,NG:].float();mean,sd=S.mean(0),S.std(0).clamp_min(.05);del S;Y=torch.as_tensor(y,device=DEV);W=torch.as_tensor(w,dtype=torch.float32,device=DEV);p=dict(mean=mean.cpu().numpy(),sd=sd.cpu().numpy())
    for kind,seed,ep in (("linear",962,12),("net",962,14),("net",963,14),("net",964,14)):
        q=t.fit(X,Y,W,mean,sd,kind,seed,ep);p.update({f"{kind}{seed}.{k}":v.cpu().numpy() for k,v in q.state_dict().items()})
    np.savez_compressed(ART,**p)

def company(sets):
    """Company networks, fitted once more when a new set arrives. WildClawBench is read by networks without Roller."""
    old=dict(np.load(COMPANY)) if COMPANY.exists() else {};need=[k for k in sets if k not in old or len(old[k])!=len(sets[k][1])]
    if need:
        import gc;R,_,c=rows();D=f5.Data(form(),R,c,BANK)
        for f in ("roller","none"):
            use=[k for k in need if (k in ("claw","roller"))==(f=="roller")]
            if use:
                s=n0.fit(D,"more",f)
                for k in use:old[k]=s(sets[k][1])
        np.savez(COMPANY,**old);del D,s;gc.collect();torch.cuda.empty_cache()
    return {k:old[k] for k in sets}
if __name__=="__main__":
    if "--encoder" in sys.argv:e3.train(epochs=1,data=data,start_from=e3.CKPT,ckpt=CKPT,state=STATE,company_weights=e4.company_weights)
    if "--version" in sys.argv:version()
