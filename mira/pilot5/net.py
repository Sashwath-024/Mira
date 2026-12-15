"""Permutation-invariant classifier for variable numbers of responses."""
import numpy as np
import torch
from torch import nn
import torch.nn.functional as F
from sklearn.feature_extraction.text import HashingVectorizer
from safetensors.torch import save_file
from .models import pool
from mira.storage import staging

SEEDS=(17,43,91)


def tensor(b):
    hashed=HashingVectorizer(analyzer="char",ngram_range=(1,4),lowercase=False,n_features=1024,
                             dtype=np.float32).transform(b.texts).toarray()
    data=np.column_stack([hashed*3,b.flags,b.good]).astype("float32")
    return data.reshape(*b.shape,-1)


class EvidenceSet(nn.Module):
    def __init__(self,n=8):
        super().__init__()
        self.project=nn.Sequential(nn.Linear(1047,64),nn.GELU(),nn.Dropout(.15))
        self.block=nn.TransformerEncoderLayer(64,4,128,.1,batch_first=True,activation="gelu")
        self.attn=nn.Linear(64,1)
        self.head=nn.Linear(64,n)

    def forward(self,x):
        active=x[:,:,-1].bool()
        any_evidence=active.any(1)
        mask=active.clone()
        mask[~any_evidence,0]=True
        z=self.block(self.project(x[:,:,:-1]),src_key_padding_mask=~mask)
        weights=self.attn(z).squeeze(-1).masked_fill(~mask,-torch.inf).softmax(1)
        h=(weights[:,:,None]*z).sum(1)
        return self.head(h)*any_evidence[:,None],F.normalize(h,dim=1)


def metric(h,y):
    diag=torch.eye(len(y),dtype=torch.bool)
    like=(y[:,None]==y[None,:]) & ~diag
    sim=h@h.T/.15
    hard=((y[:,None]==1)&(y[None,:]==6))|((y[:,None]==6)&(y[None,:]==1))
    logp=F.log_softmax((sim+.69*hard).masked_fill(diag,-1e6),1)
    return -(like*logp).sum(1).div(like.sum(1).clamp_min(1)).mean()


def train(x,seed,contrastive,folder):
    torch.manual_seed(seed)
    net=EvidenceSet()
    optim=torch.optim.AdamW(net.parameters(),lr=.0015)
    data=torch.from_numpy(x).reshape(-1,8,1048)
    y=torch.arange(8).repeat(len(data)//8)
    for _ in range(22):
        for idx in torch.randperm(len(data)).split(64):
            z=data[idx].clone()
            # Randomly withhold responses. The training loss is per episode.
            keep=torch.randint(1,9,(len(idx),1))
            z[:,:,-1]*=torch.rand(len(idx),8).argsort(1)<keep
            logits,h=net(z)
            loss=F.cross_entropy(logits,y[idx])
            if contrastive:
                loss=loss+.15*metric(h,y[idx])
            optim.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),1.)
            optim.step()
    with staging(folder/f"set-{int(contrastive)}-{seed}.safetensors") as tmp:
        save_file(net.state_dict(),str(tmp))
    return net.eval()


@torch.inference_mode()
def predict(networks,x,n):
    # Fit on sets of up to eight. For longer episodes, pool panel-level evidence.
    k=min(n,8)
    z=torch.from_numpy(x[:,:,:k].copy()).reshape(-1,k,1048)
    individual=np.stack([net(z)[0].numpy().reshape(*x.shape[:2],1,8) for net in networks])
    if n>8:
        g=n//8
        r,p,m,_,c=individual.shape
        individual=individual[:,:p//g*g].reshape(r,-1,g,m,c).sum(2)
    else:
        individual=individual[:,:,:,0]
    return individual
