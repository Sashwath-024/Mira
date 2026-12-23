"""Seven-way company network on hashed features. Unlisted releases teach their own company."""
from collections import Counter
import sys
import numpy as np
from . import train962 as t,bank962
from .train962 import r,torch,F,DEV,NG,HELD
from .collect969 import company
CODE="--code" in sys.argv;ART=t.ex.RUN/"company969.npz";ART970=t.ex.RUN/"company970.npz";SEEDS=(969,970,971)

def training(skip=(),detail=False):
    """The training replies of 966 and 968 with (company, source) in place of versions."""
    out=[];ids,keep,x=bank962.read();ok=np.flatnonzero(keep&(ids[:,1]=="train")&np.isin(ids[:,0],["known","neg_train"]));out.append(("speech",ids[ok,4],x[ok]))
    ids,keep,x=bank962.read("makers");ok=np.flatnonzero(keep&(ids[:,0]=="makertrain"));out.append(("speech",ids[ok,4],x[ok]))
    parts=r.inputs()
    for n in ("train","team_train","developer"):
        ids,x=parts[n];ok=(ids[:,5]!="")&~np.array([str(m).startswith(HELD) for m in ids[:,4]]);out.append((n,ids[ok,4],x[ok]))
    from .collect963 import RAW
    with np.load(RAW/"bank963.npz",allow_pickle=False) as a:ids,x=a["ids"],a["x"]
    ok=np.isin(ids[:,1],["train","v1"])&(ids[:,0]!="held");out.append(("bench",ids[ok,4],x[ok]))
    from .bank965 import read as five
    from .bank966 import read as six
    ids,x=five();ok=(ids[:,1]=="train")&(ids[:,0]!="held");out.append(("trace",ids[ok,4],x[ok]))
    ids,x=six()
    for s in ("nebius","dogma"):ok=(ids[:,3]==s)&(ids[:,1]=="train")&(ids[:,0]!="held");out.append((s,ids[ok,4],x[ok]))
    if CODE:
        from .bank970 import raw
        ids,x=raw("train");out+=[(str(s),ids[ids[:,3]==s,4],x[ids[:,3]==s]) for s in sorted(set(ids[:,3]))]
    out=[a for a in out if a[0] not in skip]
    y=np.concatenate([[company(m) for m in a[1]] for a in out]);rel=np.concatenate([a[1].astype(str) for a in out]);src=np.concatenate([np.full(len(a[1]),a[0]) for a in out])
    if detail:return [a[2] for a in out],y,None,rel,src
    # Companies weigh equally, then sources within a company, then releases within a source.
    n=Counter(zip(y,src,rel));rs=Counter((a,b) for a,b,_ in n);w=np.zeros(len(y));share={(a,b):min(1.,sum(v for k,v in n.items() if k[:2]==(a,b))/200) for a,b in rs};tot=Counter()
    for (a,_),v in share.items():tot[a]+=v
    w=np.array([share[a,b]/tot[a]/rs[a,b]/n[a,b,c] for a,b,c in zip(y,src,rel)])
    return [a[2] for a in out],y,np.minimum(w/w.mean(),20).astype(np.float32)

def main(skip=(),art=None):
    blocks,y,w=training(skip);X=torch.empty((len(y),blocks[0].shape[1]),dtype=torch.float16,device=DEV);i=0
    while blocks:
        b=np.asarray(blocks.pop(0),np.float16)
        for j in range(0,len(b),8192):X[i+j:i+j+len(b[j:j+8192])]=torch.from_numpy(b[j:j+8192]).to(DEV)
        i+=len(b)
    print("rows",len(y),np.bincount(y).tolist(),flush=True);S=X[:,NG:].float();mean,sd=S.mean(0),S.std(0).clamp_min(.05);Y=torch.as_tensor(y,device=DEV);W=torch.as_tensor(w,device=DEV)
    p=dict(mean=mean.cpu().numpy(),sd=sd.cpu().numpy());ep=12
    for seed in SEEDS:
        torch.manual_seed(seed);m=t.Net(X.shape[1]).to(DEV);opt=torch.optim.AdamW(m.parameters(),lr=.0015,weight_decay=.03);sch=torch.optim.lr_scheduler.OneCycleLR(opt,.0015,total_steps=ep*(len(y)//512+1),pct_start=.1)
        for e in range(ep):
            m.train();tot=0.
            for ix in torch.randperm(len(y),device=DEV).split(512):
                loss=(F.cross_entropy(m(t.prep(X[ix],mean,sd))[1],Y[ix],reduction="none",label_smoothing=.03)*W[ix]).mean();opt.zero_grad(set_to_none=True);loss.backward()
                torch.nn.utils.clip_grad_norm_(m.parameters(),2.);opt.step();sch.step();tot+=float(loss)*len(ix)
        print("seed",seed,"loss",round(tot/len(y),3),flush=True);p.update({f"{seed}.{k}":v.cpu().numpy() for k,v in m.state_dict().items()})
    np.savez_compressed(art or (ART970 if CODE else ART),**p)

def predict(sets,art=ART):
    """Mean log probability over six companies and other, per set."""
    with np.load(art,allow_pickle=False) as a:p=dict(a)
    mean,sd=(torch.from_numpy(p[k]).to(DEV) for k in ("mean","sd"));out={k:0 for k in sets}
    for s in SEEDS:
        m=t.Net(NG+len(p["mean"]));m.load_state_dict({k.split(".",1)[1]:torch.from_numpy(v) for k,v in p.items() if k.startswith(f"{s}.")});m.to(DEV).eval()
        with torch.no_grad():
            for k,(_,x,_) in sets.items():out[k]=out[k]+np.concatenate([m(t.prep(torch.from_numpy(np.array(x[i:i+4096])).to(DEV),mean,sd))[1].log_softmax(1).cpu().numpy() for i in range(0,len(x),4096)])/len(SEEDS)
    return {k:v-np.logaddexp.reduce(v,1,keepdims=True) for k,v in out.items()}
if __name__=="__main__":main()
