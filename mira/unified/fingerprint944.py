"""CPU-only version and family heads over masked single-reply fingerprints."""
import torch
from torch import nn
from torch.nn import functional as F
from scipy.special import softmax
from sklearn.linear_model import LogisticRegression
from .intake944 import v, ex, ROOT, ensure, TARGETS, WIDTH, features, np, file, save, digest, staging, threadpool_limits
from mira.current.data import family

ART=ex.RUN/"fingerprint944.npz"
META=ROOT/"reports/fingerprint944.json"
GROUP=np.array([family(m) for m in TARGETS])
SEEDS=(944,945,946)
NGRAM=WIDTH*3

class Encoder(nn.Module):
    def __init__(self,d):
        super().__init__()
        self.language=nn.Sequential(nn.Dropout(.2),nn.Linear(NGRAM,96),nn.LayerNorm(96),nn.GELU())
        self.style=nn.Sequential(nn.Linear(d-NGRAM,32),nn.GELU())
        self.fuse=nn.Sequential(nn.Dropout(.25),nn.Linear(128,64),nn.LayerNorm(64))
        self.version=nn.Linear(64,len(TARGETS))
        self.family=nn.Linear(64,3)

    def forward(self,x):
        z=self.fuse(torch.cat((self.language(x[:,:NGRAM]),self.style(x[:,NGRAM:])),1))
        return self.version(z),self.family(z),F.normalize(z,dim=1)

def scale(x,p):
    z=x.copy()
    z[:,NGRAM:]=np.clip((x[:,NGRAM:]-p["mean"])/p["sd"],-4,4)/np.sqrt(x.shape[1]-NGRAM)
    return z

def availability(y,panel):
    masks={k:np.isin(np.arange(len(TARGETS)),y[panel==k]) for k in np.unique(panel)}
    return torch.from_numpy(np.stack([masks[k] for k in panel]))

def train(x,y,w,panel=None):
    ensure(set(y)==set(range(len(TARGETS))),"missing classes")
    p=dict(mean=x[:,NGRAM:].mean(0),sd=np.maximum(x[:,NGRAM:].std(0),.05))
    x=scale(x,p)
    linear=LogisticRegression(alpha=.2,max_iter=500).fit(x,y,sample_weight=w)
    ensure(max(linear.n_iter_)<500,"linear")
    p.update(linear=linear.coef_,bias=linear.intercept_)
    inputs=torch.from_numpy(x)
    allowed=availability(y,panel) if panel is not None else None
    target=torch.as_tensor(y,dtype=torch.long)
    fam=torch.as_tensor(GROUP[y],dtype=torch.long)
    weights=torch.as_tensor(w,dtype=torch.float32)
    for seed in SEEDS:
        torch.manual_seed(seed)
        net=Encoder(x.shape[1])
        opt=torch.optim.AdamW(net.parameters(),lr=.0015,weight_decay=.02)
        for epoch in range(18):
            net.train()
            for ix in torch.randperm(len(y)).split(128):
                ver,aux,_=net(inputs[ix])
                if allowed is not None:ver=ver.masked_fill(~allowed[ix],-1e4)
                loss=F.cross_entropy(ver,target[ix],reduction="none")
                loss=loss+.3*F.cross_entropy(aux,fam[ix],reduction="none")
                opt.zero_grad(set_to_none=True)
                (loss*weights[ix]).mean().backward()
                nn.utils.clip_grad_norm_(net.parameters(),2.)
                opt.step()
        net.eval()
        with torch.no_grad():
            _,_,z=net(inputs)
            centers=torch.stack([(z[target==j]*weights[target==j,None]).sum(0) for j in range(len(TARGETS))])
            p[str(seed)+"center"]=F.normalize(centers,dim=1).numpy()
        p.update({str(seed)+k:a.detach().numpy() for k,a in net.state_dict().items()})
        print("trained",seed,flush=True)
    ensure(all(np.isfinite(a).all() for a in p.values()),"training")
    return p

def predict(x,p):
    x=scale(x,p)
    linear=x@p["linear"].T+p["bias"]
    results=[]
    with torch.no_grad():
        for seed in SEEDS:
            net=Encoder(x.shape[1])
            net.load_state_dict({k:torch.from_numpy(p[str(seed)+k]) for k in net.state_dict()})
            net.eval()
            ver,aux,z=net(torch.from_numpy(x))
            results.append((ver.numpy(),aux.numpy(),z.numpy()@p[str(seed)+"center"].T))
    ver,aux,cos=[np.mean(a,axis=0) for a in zip(*results)]
    return dict(linear=linear,neural=ver,ensemble=(linear+ver)/2,centroid=ver),aux,cos

def confidence(scores,cos):
    return {k:cos[np.arange(len(z)),z.argmax(1)] if k=="centroid" else softmax(z,axis=1).max(1)
            for k,z in scores.items()}

def persist(p):
    if not ART.exists():
        with staging(ART) as tmp:
            with tmp.open("wb") as f:np.savez_compressed(f,**p)
    with np.load(ART,allow_pickle=False) as stored:
        for k,a in p.items():np.testing.assert_allclose(a,stored[k],atol=1e-6)
    return digest(ART)

def query(text):
    t=v.clean(text)
    if not t:return None
    meta=file(META)
    ensure(digest(ART)==meta["sha"],"fingerprint")
    with np.load(ART,allow_pickle=False) as data:
        scores,_,cos=predict(features([t]),dict(data))
    conf=confidence(scores,cos)
    return {k:TARGETS[z[0].argmax()] if conf[k][0]>=meta["cuts"][k] else "abstain" for k,z in scores.items()}

if __name__=="__main__":
    import sys
    torch.set_num_threads(1)
    with threadpool_limits(1):
        print("Experimental only. Unknown replies can receive incorrect names. Supply one reply via standard input.")
        print(query(sys.stdin.read(32769)) or "No decision. Missing, filtered or too long.")
