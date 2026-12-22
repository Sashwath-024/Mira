"""Transfer a classifier trained only on independently grouped new responses."""
from . import native959 as sp, screen954 as s, receipt957 as q, sol958
from .screen954 import net,ev,np,ROOT,ex,file,digest,ensure,softmax,r,threadpool_limits,ag
from torch.nn import functional as F
torch=net.torch
ART=ex.RUN/"model960.npz"
REPORT=ROOT/"reports/model960.json"

def split(bank,k):
    take=bank["ids"][:,0]==k
    return bank["ids"][take],bank["x"][take]

def centered(z):
    return z-z.mean(1,keepdims=True)

def unit(x):
    return x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-9)

def fit(bank,old):
    ids,x=split(bank,"train")
    y=ev.targets(ids)
    ensure(min(y)>=0,"outside")
    classes=np.flatnonzero(np.bincount(y)>=40)
    use=np.isin(y,classes)
    x=net.scale(x[use],old)
    y=y[use]
    print("training",len(y),classes,flush=True)
    w=len(y)/(len(classes)*np.bincount(y)[y])
    lr=net.LogisticRegression(alpha=.2,max_iter=500).fit(x,y,sample_weight=w)
    ensure(max(lr.n_iter_)<500,"convergence")
    p=dict(classes=classes,w=lr.coef_,b=lr.intercept_,centers=unit(np.stack([x[y==i].mean(0) for i in classes])))
    print("linear",lr.n_iter_,flush=True)
    torch.manual_seed(944)
    model=net.Encoder(x.shape[1])
    opt=torch.optim.AdamW(model.parameters(),lr=.0015,weight_decay=.02)
    inp=torch.from_numpy(x)
    label=torch.LongTensor(np.searchsorted(classes,y))
    fam=torch.LongTensor(net.GROUP[y])
    weight=torch.FloatTensor(w)
    for epoch in range(18):
        for ix in torch.randperm(len(y)).split(128):
            ver,aux,_=model(inp[ix])
            loss=F.cross_entropy(ver[:,classes],label[ix],reduction="none")
            loss=loss+.3*F.cross_entropy(aux,fam[ix],reduction="none")
            opt.zero_grad(set_to_none=True)
            (loss*weight[ix]).mean().backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(),2.)
            opt.step()
        if epoch%6==5:print(epoch+1,flush=True)
    p.update({k:a.detach().numpy() for k,a in model.state_dict().items()})
    ag.persist(ART,**p)
    return p

def evidence(x,p):
    model=net.Encoder(x.shape[1])
    model.load_state_dict({k:torch.from_numpy(p[k]) for k in model.state_dict()})
    model.eval()
    with torch.no_grad():z=model(torch.from_numpy(x))[0].numpy()
    return [centered(x@p["w"].T+p["b"]),centered(z[:,p["classes"]])]

def scores(x,p,g):
    cos=unit(x)@p["centers"].T
    return np.column_stack([x@g["w"]+g["b"],cos.max(1)-cos.mean(1)])

def reference():
    return r.load(net.ART,net.META),r.load(ex.RUN/"conditional954.npz",ROOT/"reports/conditional954.json")

def train():
    bank=r.load(sp.ART,sp.REPORT)
    old,_=reference()
    fit(bank,old)
if __name__=="__main__":
    torch.set_num_threads(2)
    with threadpool_limits(1):train()
