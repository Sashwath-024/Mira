"""Company encoder with source holdout. See research/study972.md."""
import random,sys,time
from collections import Counter
import numpy as np
from . import encoder963 as en,bank970,roster962 as ro
from .train962 import K,HELD,r,torch,nn,F
from .collect969 import company
CKPT=lambda f:en.ENC/f"company972-{f}.pt"
FOLDS={"A":("longtail","program","trace"),"B":("team","nebius","dogma"),"full":()}

def rows(fold):
    import gzip,json
    from .bank965 import texts as t5
    from .bank966 import texts as t6
    old,w=en.training();ix=np.random.default_rng(972).choice(len(old),12000,replace=False,p=w/w.sum())
    out=[(t,g or ro.KNOWN[y],s) for t,y,s,g in (old[i] for i in ix)]
    more=[(a[7],a[4],"trace") for a in t5() if a[1]=="train" and a[0]!="held"]+[(a[7],a[4],a[3]) for a in t6() if a[1]=="train" and a[0]!="held"]+[(a[7],a[4],a[2]) for a in bank970.rows("train")]
    ids,_=r.inputs()["team_train"]
    with gzip.open(en.RAW/"text-team949.json.gz","rt",encoding="utf-8") as f:team=json.load(f)
    more+=[(team[i[5]],i[4],"team") for i in ids if i[5] in team and not str(i[4]).startswith(HELD)]
    n=Counter()
    for j in np.random.default_rng(972).permutation(len(more)):
        t,m,s=more[j]
        if s in FOLDS[fold] or n[s,m]>=250:continue
        n[s,m]+=1;out.append(more[j])
    return out

def train(fold,epochs=2,bs=24,rate=3e-5):
    random.seed(972);torch.manual_seed(972);R=rows(fold);y=np.array([company(m) for _,m,_ in R]);n=Counter((a,s,m) for a,(_,m,s) in zip(y,R))
    rel=Counter((a,s) for a,s,_ in n);size=Counter()
    for (a,s,_),v in n.items():size[a,s]+=v
    share={k:min(1.,(v/200)**.5) for k,v in size.items()};tot=Counter()
    for (a,_),v in share.items():tot[a]+=v
    w=np.array([share[a,s]/tot[a]/rel[a,s]/n[a,s,m] for a,(_,m,s) in zip(y,R)]);w=(w/w.mean()).clip(0,6)
    print(fold,len(R),"rows",Counter(a[2] for a in R),np.bincount(y).tolist(),flush=True)
    seqs=en.tok([a[0] for a in R]);m=en.Model();m.load_state_dict(torch.load(en.CKPT,weights_only=True));m=m.cuda()
    for k,p in m.named_parameters():p.requires_grad_(not (k.startswith("version") or "embeddings" in k or any(f"layers.{i}." in k for i in range(8))))
    body=[p for k,p in m.named_parameters() if k.startswith("body") and p.requires_grad];head=list(m.family.parameters())
    opt=torch.optim.AdamW([dict(params=body,lr=rate),dict(params=head,lr=rate*20)],weight_decay=.02,fused=True);total=epochs*(len(R)//bs);sch=torch.optim.lr_scheduler.OneCycleLR(opt,[rate,rate*20],total_steps=total+epochs,pct_start=.08);t0=time.time();step=0
    for e in range(epochs):
        order=np.random.default_rng(e).permutation(len(R));m.train();run=0.
        for i in range(0,len(R)-bs+1,bs):
            ix=order[i:i+bs];cut=[]
            for j in ix:
                s=seqs[j];k=min(len(s),random.choice((64,128,en.LEN,en.LEN)));a=random.choice((0,random.randint(0,len(s)-k)));cut.append(s[a:a+k])
            ids,mask=en.batch(cut)
            with torch.autocast("cuda",dtype=torch.bfloat16):f=m(ids,mask)[1]
            loss=(F.cross_entropy(f.float(),torch.as_tensor(y[ix]).cuda(),reduction="none",label_smoothing=.03)*torch.as_tensor(w[ix],dtype=torch.float32).cuda()).mean()
            opt.zero_grad(set_to_none=True);loss.backward();nn.utils.clip_grad_norm_(m.parameters(),1.);opt.step();sch.step();run+=float(loss.detach());step+=1
            if step%200==0:print(fold,e,step,total,round(run/(i//bs+1),3),f"{time.time()-t0:.0f}s",flush=True)
    torch.save(m.state_dict(),CKPT(fold));print("saved",fold,flush=True)

class Head(nn.Module):
    """Expose the company head where the shared scorer expects the version head."""
    def __init__(s,m):super().__init__();s.m=m
    def forward(s,ids,mask):
        f=s.m(ids,mask)[1];return torch.nn.functional.pad(f,(0,K+1-f.shape[1]),value=-1e4),None

def predict(sets,fold):
    m=Head(en.trained(CKPT(fold)));out={}
    for k,(_,_,ts) in sets.items():
        p=en.predict(ts,m)[:,:7];out[k]=p-np.logaddexp.reduce(p,1,keepdims=True)
    return out
if __name__=="__main__":
    for f in sys.argv[1:]:train(f)
