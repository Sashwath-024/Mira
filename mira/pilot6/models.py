"""Matched classifiers for the reference and challenger methods."""
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from sklearn.feature_extraction.text import TfidfVectorizer,HashingVectorizer
from sklearn.linear_model import LogisticRegression
from safetensors.torch import save_file
from mira.storage import staging
from mira.pilot5.net import EvidenceSet
from .collect import ROOT,direct,save,file,digest,ensure,hashlib
from . import bge
from .data import forms
from .policy import select

SEEDS=(17,43,91)


def fit(x,y):
    model=LogisticRegression(alpha=1.,max_iter=600).fit(x,y)
    ensure(model.n_iter_.max()<600 and np.array_equal(model.classes_,np.arange(10)),"fit")
    return model


def embeddings(text):
    unique,inv=np.unique(text,return_inverse=True)
    folder=direct(ROOT/"runs/p6-bge")
    folder.mkdir(exist_ok=True)
    key=hashlib.sha256(digest(ROOT/"mira/pilot6/bge.py").encode())
    for t in unique:
        key.update(hashlib.sha256(t.encode()).digest())
    path=direct(folder/(key.hexdigest()+".npy"))
    log=direct(path.with_suffix(".json"))
    if log.exists():
        ensure(file(log)["digest"]==digest(path),"encoder drift")
        x=np.load(path,allow_pickle=False)
    else:
        x=bge.encode(unique.tolist())
        with staging(path) as tmp:
            with tmp.open("wb") as f:
                np.save(f,x,allow_pickle=False)
        save(log,dict(digest=digest(path)))
    ensure(x.shape==(len(unique),384),"encoder shape")
    return x[inv]


def signals(text):
    features=[]
    for t in text:
        features.append([np.log1p(len(t))/5,np.log1p(len(t.split()))/4,t.count("\n")/max(1,len(t)),
                         t.startswith(" "),t.startswith("`"),t.endswith("."),t.strip().isdigit(),
                         t.strip().startswith(("[","{")),t.strip().endswith(("]", "}")),
                         "def " in t,"for " in t,"return " in t,"=" in t,":" in t,
                         t.isupper(),t.islower(),t.strip()==t,"#" in t,
                         t.startswith("\n"),"*" in t,"(" in t,"," in t,"-" in t])
    return np.asarray(features,dtype=np.float32)


def tensor(block):
    h=HashingVectorizer(analyzer="char",ngram_range=(1,4),lowercase=False,n_features=1024,
                         dtype=np.float32).transform(block.text).toarray()
    return np.column_stack([h*3,signals(block.text),block.good]).astype(np.float32).reshape(*block.shape,-1)


def metric(h,y):
    same=y[:,None]==y[None,:]
    diag=torch.eye(len(y),dtype=torch.bool)
    like=same&~diag
    family=torch.tensor([0,1,1,2,2,1,1,3,1,1])[y]
    hard=(family[:,None]==family[None,:])&~same
    score=F.log_softmax((h@h.T/.15+.69*hard).masked_fill(diag,-1e6),1)
    return -(like*score).sum(1).div(like.sum(1).clamp_min(1)).mean()


def train(data,seed,hard,folder):
    torch.manual_seed(seed)
    net=EvidenceSet(10)
    optim=torch.optim.AdamW(net.parameters(),lr=.0015)
    x=torch.from_numpy(data).reshape(-1,10,1048)
    y=torch.arange(10).repeat(len(x)//10)
    for _ in range(22):
        for idx in torch.randperm(len(y)).split(64):
            batch=x[idx].clone()
            keep=torch.randint(1,11,(len(idx),1))
            batch[:,:,-1]*=torch.rand(len(idx),10).argsort(1)<keep
            logits,h=net(batch)
            loss=F.cross_entropy(logits,y[idx])
            if hard:
                loss=loss+.15*metric(h,y[idx])
            optim.zero_grad()
            loss.backward()
            nn.utils.clip_grad_norm_(net.parameters(),1.)
            optim.step()
    with staging(folder/f"net-{int(hard)}-{seed}.safetensors") as tmp:
        save_file(net.state_dict(),str(tmp))
    return net.eval()


@torch.inference_mode()
def infer(nets,x,trust=None):
    # Same trained parameters. Incorporate a log reliability prior at pooling only.
    inp=torch.from_numpy(x.copy()).reshape(-1,*x.shape[-2:])
    outputs=[]
    for net in nets:
        pred=[]
        for start in range(0,len(inp),64):
            z=inp[start:start+64]
            if trust is None:
                pred.append(net(z)[0])
            else:
                valid=z[:,:,-1].bool()
                active=valid.any(1)
                valid[~active,0]=True
                h=net.block(net.project(z[:,:,:-1]),src_key_padding_mask=~valid)
                bias=torch.tensor(trust.reshape(-1,x.shape[2])[start:start+len(z)],dtype=h.dtype).log()
                a=(net.attn(h).squeeze(-1)+bias).masked_fill(~valid,-torch.inf).softmax(1)
                pred.append(net.head((a[:,:,None]*h).sum(1))*active[:,None])
        outputs.append(torch.cat(pred).numpy().reshape(*x.shape[:2],10))
    return np.stack(outputs)


class Bank:
    def __init__(self,a,b,folder):
        ensure(a.ids==b.ids==list(range(10)) and a.panels==b.panels==list(range(16)) and
               (a.env,b.env)==("base","tight"),"fit partition")
        text=np.concatenate([a.text,b.text])
        good=np.concatenate([a.good,b.good])
        y=np.concatenate([a.y,b.y])[good]
        self.vec=TfidfVectorizer(analyzer="char",ngram_range=(3,5),max_features=8000,
                                 lowercase=False).fit(text[good])
        x=self.vec.transform(text[good])
        self.linear=fit(x,y)
        # Average normalized character signatures, one per source.
        self.centers=np.stack([np.asarray(x[y==i].mean(0)).ravel() for i in range(10)])
        self.encoder=fit(np.concatenate([a.embedding,b.embedding])[good],y)
        data=np.concatenate([tensor(a),tensor(b)])
        self.nets={name:[train(data,seed,hard,folder) for seed in SEEDS]
                   for name,hard in (("attention",False),("contrastive",True))}
        np.savez_compressed(folder/"linear.npz",centers=self.centers,coef=self.linear.coef_,
            intercept=self.linear.intercept_,idf=self.vec.idf_,terms=self.vec.get_feature_names_out().astype(str),
            bge_coef=self.encoder.coef_,bge_intercept=self.encoder.intercept_)

    def raw(self,b):
        return (self.linear.decision_function(self.vec.transform(b.text))*b.good[:,None]).reshape(*b.shape,10)

    def side(self,b,order,tab):
        selected=select(tensor(b),order)
        trust=tab["reliability"].mean((1,2))[select(b.kind,order)]
        vectors=self.vec.transform(b.text)
        # Squared Euclidean distance to fitted centroids without dense raw text vectors.
        sim=vectors@self.centers.T
        dist=np.asarray(vectors.multiply(vectors).sum(1))+np.square(self.centers).sum(1)-2*sim
        d=select((dist*b.good[:,None]).reshape(*b.shape,10),order)
        soft=select((self.encoder.decision_function(b.embedding)*b.good[:,None]).reshape(*b.shape,10),order)
        ok=select(b.good.reshape(b.shape),order)
        result={}
        for n in (4,8):
            values={}
            for name,nets in self.nets.items():
                pred=infer(nets,selected[:,:,:n])
                for seed,z in zip(SEEDS,pred,strict=True):
                    values[name+str(seed)]=z
                values[name]=pred.mean(0)
            values["reliable_attn"]=infer(self.nets["attention"],selected[:,:,:n],trust[:,:,:n]).mean(0)
            values["bge"]=soft[:,:,:n].sum(2)
            denom=ok[:,:,:n].sum(2)
            values["distance"]=np.where(denom>0,d[:,:,:n].sum(2).min(-1)/np.maximum(denom,1),2.)
            result[n]=values
        return result
