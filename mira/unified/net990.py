"""Company networks that separate the writer from the setting, chosen by source holdout. See research/study990.md."""
import json,sys,time
from collections import Counter
import numpy as np
from . import company969 as co,train962 as t,collect990 as c3,bank970,score966 as s6,score972 as s2
from .train962 import torch,nn,F,DEV,NG,ROOT
from .collect969 import company
REPORT=ROOT/"reports/net990.json";ART=t.ex.RUN/"company990.npz";NAME=s2.NAME;KINDS=("old","more","offset","release","release offset");NEW=("roller","robot")
FOLDS=("longtail","program","trace","team_train","nebius","dogma","robot","roller","none")

def weights(y,src,rel):
    """The 970 weights: companies equal, then sources, then releases."""
    n=Counter(zip(y,src,rel));rs=Counter((a,b) for a,b,_ in n);size=Counter()
    for (a,b,_),v in n.items():size[a,b]+=v
    share={k:min(1.,v/200) for k,v in size.items()};tot=Counter()
    for (a,_),v in share.items():tot[a]+=v
    w=np.array([share[a,b]/tot[a]/rs[a,b]/n[a,b,c] for a,b,c in zip(y,src,rel)]);return np.minimum(w/w.mean(),20).astype(np.float32)

class Data:
    """Every training reply on the GPU once, with source, release and company."""
    def __init__(s):
        co.CODE=True;blocks,_,_,rel,src=co.training(detail=True);new=c3.read("train")
        for n,(ids,x,_) in new.items():blocks.append(x);rel=np.r_[rel,ids[:,4]];src=np.r_[src,np.full(len(ids),n)]
        s.src=src.astype(str);s.rel=np.array([str(a).lower().split("/")[-1] for a in rel]);s.y=np.array([company(a) for a in s.rel]);N=len(s.y)
        s.X=torch.empty((N,blocks[0].shape[1]),dtype=torch.float16,device=DEV);i=0
        while blocks:
            b=np.asarray(blocks.pop(0),np.float16)
            for j in range(0,len(b),8192):s.X[i+j:i+j+len(b[j:j+8192])]=torch.from_numpy(b[j:j+8192]).to(DEV)
            i+=len(b)
        assert i==N;print("rows",N,{a:np.bincount(s.y[s.src==a],minlength=7).tolist() for a in sorted(set(s.src))},flush=True)

class Net(nn.Module):
    def __init__(s,d,k):super().__init__();s.b=t.Net(d);s.b.version=nn.Linear(192,k);s.b.family=nn.Identity()
    def forward(s,x):return s.b(x)[0]

def fit(D,kind,skip,seeds=(973,974,975),ep=12):
    """Networks for one candidate without one source. Returns a scorer of company log probabilities."""
    keep=~np.isin(D.src,[skip,*(NEW if kind=="old" else ())]);ix=np.flatnonzero(keep);y,src,rel=D.y[ix],D.src[ix],D.rel[ix];w=torch.as_tensor(weights(y,src,rel),device=DEV)
    S=sorted(set(src));si=torch.as_tensor([S.index(a) for a in src],device=DEV);R=sorted(set(rel));byrel="release" in kind;off="offset" in kind
    C=torch.as_tensor([company(a) for a in R] if byrel else list(range(7)),device=DEV);lab=torch.as_tensor([R.index(a) for a in rel] if byrel else y,device=DEV);G=torch.as_tensor(ix,device=DEV)
    s=D.X[G][:,NG:].float();mean,sd=s.mean(0),s.std(0).clamp_min(.05);del s;nets=[]
    for seed in seeds:
        torch.manual_seed(seed);m=Net(D.X.shape[1],len(C)).to(DEV);B=nn.Parameter(torch.zeros(len(S),7,device=DEV))
        opt=torch.optim.AdamW([dict(params=m.parameters(),lr=.0015,weight_decay=.03),dict(params=[B],lr=.03,weight_decay=0)]);n=len(ix);sch=torch.optim.lr_scheduler.OneCycleLR(opt,[.0015,.03],total_steps=ep*(n//512+1),pct_start=.1)
        for e in range(ep):
            m.train();tot=0.
            for q in torch.randperm(n,device=DEV).split(512):
                z=m(t.prep(D.X[G[q]],mean,sd))
                if off:z=z+B[si[q]][:,C]
                loss=(F.cross_entropy(z,lab[q],reduction="none",label_smoothing=.03)*w[q]).mean()+(.002*(B**2).sum(1).mean() if off else 0)
                opt.zero_grad(set_to_none=True);loss.backward();nn.utils.clip_grad_norm_(m.parameters(),2.);opt.step();sch.step();tot+=float(loss.detach())*len(q)
        nets.append(m.eval())
    def score(x):
        out=0
        with torch.no_grad():
            for m in nets:
                p=[]
                for i in range(0,len(x),4096):
                    b=x[i:i+4096];b=b if torch.is_tensor(b) else torch.from_numpy(np.array(b)).to(DEV);z=m(t.prep(b,mean,sd)).log_softmax(1)
                    p.append(torch.stack([z[:,C==c].logsumexp(1) if (C==c).any() else torch.full((len(z),),-30.,device=DEV) for c in range(7)],1))
                out=out+torch.cat(p).cpu().numpy()/len(nets)
        return out-np.logaddexp.reduce(out,1,keepdims=True)
    score.loss=tot/n;score.parts=dict(nets=nets,mean=mean,sd=sd,C=C);return score

def extra():
    d=s2.sources();from .collect972 import read
    out={k:d[k] for k in ("claw","lhtb cal","tau","speech cal","bench cal")};out["android"]=read()["android"];return out

def recall(y,z):
    v=z[:,:6].argmax(1);return {NAME[c]:float((v==c)[y==c].mean()) for c in range(6) if (y==c).sum()>=5}

CHECK=("speech cal","bench cal")
def table(R):
    use=[k for k in R if k not in CHECK];return dict(mean=float(np.mean([np.mean(list(R[k].values())) for k in use])),first_three=float(np.mean([R[k][c] for k in use for c in NAME[:3] if c in R[k]])),other_three=float(np.mean([R[k][c] for k in use for c in NAME[3:] if c in R[k]])),
        check=float(np.mean([v for k in CHECK for v in R[k].values()])),by_source=R)

def main():
    D=Data();E=extra();Z={}
    for kind in KINDS:
        t0=time.time()
        for f in FOLDS:
            if kind=="old" and f in NEW:continue
            s=fit(D,kind,f)
            if f!="none":Z[f"{kind}|{f}"]=s(D.X[torch.as_tensor(np.flatnonzero(D.src==f),device=DEV)])
            if f=="roller":Z[f"{kind}|claw"]=s(E["claw"][1])
            if f=="none":
                for k in E:
                    if k!="claw" or kind=="old":Z[f"{kind}|{k}"]=s(E[k][1])
                if kind=="old":
                    for a in NEW:Z[f"old|{a}"]=s(D.X[torch.as_tensor(np.flatnonzero(D.src==a),device=DEV)])
            del s;torch.cuda.empty_cache();print(kind,f,f"{time.time()-t0:.0f}s",flush=True)
        np.savez(c3.OUT/"net990.npz",**Z)
    choose(D,E,Z)

def choose(D,E,Z):
    Y={f:D.y[D.src==f] for f in FOLDS if f!="none"}|{k:np.array([company(m) for m in v[0][:,4]]) for k,v in E.items()};T={}
    C={k:{f:Z[f"{k}|{f}"] for f in Y} for k in KINDS}
    for i,a in enumerate(KINDS):
        for b in KINDS[i+1:]:C[f"{a} + {b}"]={f:.5*C[a][f]+.5*C[b][f] for f in Y}
    for n,z in C.items():T[n]=table({f:recall(Y[f],z[f]) for f in Y})
    old=T["old"];ok={n:v for n,v in T.items() if v["first_three"]>=old["first_three"]-.05 and v["check"]>=old["check"]-.02};best=max(ok,key=lambda n:ok[n]["mean"])
    for n,v in T.items():print(f"{n:28s}",*(round(v[k],3) for k in ("mean","first_three","other_three","check")),"" if n in ok else "(dropped)","<- chosen" if n==best else "")
    for f in Y:print(f,{n:{c:round(v,2) for c,v in T[n]["by_source"][f].items()} for n in dict.fromkeys(("old","more",best))})
    REPORT.write_text(json.dumps(dict(chosen=best,candidates=T),indent=1),encoding="utf-8",newline="\n")
if __name__=="__main__":main()
