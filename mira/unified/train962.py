"""Pooled 32-way training with an explicit none-of-these class. GPU if present."""
import sys
from collections import Counter
import numpy as np
from . import roster962 as ro,bank962,score960 as old
from .score960 import r,q,sol958,net,ev,ex,ROOT
torch=net.torch;nn=torch.nn;F=nn.functional
DEV="cuda" if torch.cuda.is_available() else "cpu"
K=len(ro.KNOWN);NG=net.NGRAM
FAM=np.array([*ro.FAMILY,len(ro.FAMILIES)])
MAKERS="--makers" in sys.argv;CODE="--code" in sys.argv;AGENTS=MAKERS or CODE or "--agents" in sys.argv;TRACE=AGENTS or "--trace" in sys.argv;BENCH=TRACE or "--bench" in sys.argv
ART=ex.RUN/("model970.npz" if CODE else "model968.npz" if MAKERS else "model966.npz" if AGENTS else "model965.npz" if TRACE else "model963.npz" if BENCH else "model962.npz")
HELD=("meta/","amazon/","tencent/","prime-intellect/")

def target(label):
    s=str(label).split("/")[-1]
    return ro.KNOWN.index(s) if s in ro.KNOWN else K

class Net(nn.Module):
    def __init__(self,d,width=384):
        super().__init__()
        self.language=nn.Sequential(nn.Dropout(.3),nn.Linear(NG,width),nn.LayerNorm(width),nn.GELU())
        self.style=nn.Sequential(nn.Linear(d-NG,48),nn.GELU())
        self.fuse=nn.Sequential(nn.Dropout(.3),nn.Linear(width+48,192),nn.LayerNorm(192),nn.GELU(),nn.Dropout(.2))
        self.version=nn.Linear(192,K+1);self.family=nn.Linear(192,len(ro.FAMILIES)+1)
    def forward(self,x):
        z=self.fuse(torch.cat((self.language(x[:,:NG]),self.style(x[:,NG:])),1))
        return self.version(z),self.family(z)

class Linear(nn.Module):
    def __init__(self,d,width=0):
        super().__init__();self.a=nn.Linear(d,K+1);self.b=nn.Linear(d,len(ro.FAMILIES)+1)
        nn.init.zeros_(self.a.weight);nn.init.zeros_(self.b.weight)
    def forward(self,x):return self.a(x),self.b(x)

def extra():
    """Earlier licensed training banks. Held families never enter."""
    parts=r.inputs();out=[]
    for name in ("train","team_train","developer"):
        ids,x=parts[name];y=np.array([target(m) for m in ids[:,4]])
        ok=(ids[:,5]!="")&~np.array([str(m).startswith(HELD) for m in ids[:,4]])
        if name=="developer":ok&=y==K
        out.append((name,y[ok],x[ok].astype(np.float16)))
    if BENCH:
        from .collect963 import RAW
        with np.load(RAW/"bank963.npz",allow_pickle=False) as a:ids,x=a["ids"],a["x"]
        ok=np.isin(ids[:,1],["train","v1"])&(ids[:,0]!="held")
        out.append(("bench",np.array([target(m) for m in ids[ok,4]]),x[ok]))
    if TRACE:
        # Four owner groups count as four sources, so no single publisher dominates the coding share.
        from .bank965 import read
        ids,x=read();ok=(ids[:,1]=="train")&(ids[:,0]!="held");g=np.array([int(ex_hash(o),16)%4 for o in ids[:,2]])
        for j in range(4):
            m=ok&(g==j);out.append((f"trace{j}",np.array([target(a) for a in ids[m,4]],dtype=int),x[m]))
    if AGENTS:
        from .bank966 import read as agents
        ids,x=agents()
        for s in ("nebius","dogma"):
            m=(ids[:,3]==s)&(ids[:,1]=="train")&(ids[:,0]!="held");out.append((s,np.array([target(a) for a in ids[m,4]],dtype=int),x[m]))
    if CODE:
        from .bank970 import raw
        ids,x=raw("train")
        for s in sorted(set(ids[:,3])):m=ids[:,3]==s;out.append((str(s),np.array([target(a) for a in ids[m,4]],dtype=int),x[m]))
    if MAKERS:
        # Each added release counts as its own source inside the none class, as in 962.
        ids,keep,x=bank962.read("makers")
        for m in sorted(set(ids[ids[:,0]=="makertrain",4])):
            ix=np.flatnonzero((ids[:,4]==m)&(ids[:,0]=="makertrain")&keep);out.append(("maker/"+m,np.full(len(ix),K),np.asarray(x[ix])))
    return out,parts

def ex_hash(o):
    import hashlib
    return hashlib.sha256(("group/"+o).encode()).hexdigest()[:8]

def training():
    ids,keep,x=bank962.read()
    known=ids[:,0]=="known"
    take=keep&(ids[:,1]=="train")&(known|(ids[:,0]=="neg_train"))
    ix=np.flatnonzero(take)
    y=np.array([target(m) if k else K for m,k in zip(ids[ix,4],known[ix])])
    # The none class balances its releases, known labels balance their sources.
    src=np.array(["speech/"+(str(m) if j==K else "") for m,j in zip(ids[ix,4],y)])
    more,parts=extra()
    blocks=[np.asarray(x[ix])]+[b for _,_,b in more]
    src=np.concatenate([src]+[np.full(len(y2),n) for n,y2,_ in more])
    y=np.concatenate([y]+[y2 for _,y2,_ in more])
    n=Counter(zip(y.tolist(),src.tolist()))
    share={k:min(1.,v/40) for k,v in n.items()}
    total=Counter()
    for (j,s),v in share.items():total[j]+=v
    w=np.array([share[j,s]/(total[j]*n[j,s]) for j,s in zip(y.tolist(),src.tolist())])
    w[y==K]*=6
    return blocks,y,(w/w.mean()).astype(np.float32),parts

def fit(X,y,w,mean,sd,kind,seed,epochs):
    torch.manual_seed(seed);d=X.shape[1]
    m=(Net if kind=="net" else Linear)(d).to(DEV)
    steps=epochs*(len(y)//512+1)
    opt=torch.optim.AdamW(m.parameters(),lr=.0015 if kind=="net" else .02,weight_decay=.03 if kind=="net" else 1e-4)
    sch=torch.optim.lr_scheduler.OneCycleLR(opt,opt.param_groups[0]["lr"],total_steps=steps,pct_start=.1)
    fam=torch.as_tensor(FAM,device=DEV)
    for e in range(epochs):
        m.train();tot=0.
        for ix in torch.randperm(len(y),device=DEV).split(512):
            v,f=m(prep(X[ix],mean,sd))
            loss=F.cross_entropy(v,y[ix],reduction="none",label_smoothing=.03)+.3*F.cross_entropy(f,fam[y[ix]],reduction="none")
            loss=(loss*w[ix]).mean();opt.zero_grad(set_to_none=True);loss.backward()
            nn.utils.clip_grad_norm_(m.parameters(),2.);opt.step();sch.step();tot+=float(loss)*len(ix)
    print(kind,seed,"loss",round(tot/len(y),3),flush=True)
    return m.eval()

def prep(x,mean,sd):
    x=x.float()
    return torch.cat((x[:,:NG],((x[:,NG:]-mean)/sd).clamp(-4,4)/(x.shape[1]-NG)**.5),1)

def predict(models,x,mean,sd):
    """Per model log probabilities over the 32 labels plus none."""
    out=[]
    with torch.no_grad():
        for i in range(0,len(x),4096):
            b=prep(torch.from_numpy(np.array(x[i:i+4096])).to(DEV),mean,sd)
            out.append(torch.stack([m(b)[0].log_softmax(1) for m in models]).cpu().numpy())
    return np.concatenate(out,1)

def main():
    blocks,y,w,_=training()
    n=sum(map(len,blocks));X=torch.empty((n,blocks[0].shape[1]),dtype=torch.float16,device=DEV);i=0
    while blocks:
        b=blocks.pop(0)
        for j in range(0,len(b),8192):X[i+j:i+j+len(b[j:j+8192])]=torch.from_numpy(b[j:j+8192]).to(DEV)
        i+=len(b)
    print("rows",n,"labels",np.bincount(y).tolist(),flush=True)
    S=X[:,NG:].float();mean,sd=S.mean(0),S.std(0).clamp_min(.05)
    Y=torch.as_tensor(y,device=DEV);W=torch.as_tensor(w,device=DEV)
    p=dict(mean=mean.cpu().numpy(),sd=sd.cpu().numpy())
    for kind,seed,ep in (("linear",962,12),("net",962,14),("net",963,14),("net",964,14)):
        m=fit(X,Y,W,mean,sd,kind,seed,ep)
        p.update({f"{kind}{seed}.{k}":v.cpu().numpy() for k,v in m.state_dict().items()})
    np.savez_compressed(ART,**p)

def models(art=None):
    with np.load(art or ART,allow_pickle=False) as a:p=dict(a)
    out=[]
    for tag in ("linear962","net962","net963","net964"):
        s={k.split(".",1)[1]:torch.from_numpy(v) for k,v in p.items() if k.startswith(tag+".")}
        m=(Linear if tag[0]=="l" else Net)(NG+len(p["mean"]));m.load_state_dict(s);out.append(m.to(DEV).eval())
    return out,torch.from_numpy(p["mean"]).to(DEV),torch.from_numpy(p["sd"]).to(DEV)
if __name__=="__main__":main()
