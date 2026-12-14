"""Fit shared single-response scorers on blocked panels. No development target leakage."""
import json
import platform
import subprocess
import time
from importlib.metadata import version

import numpy as np
from scipy.sparse import hstack,csr_matrix
from sklearn.feature_extraction.text import TfidfVectorizer,HashingVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
import torch
from torch import nn
from safetensors.torch import save_file
from threadpoolctl import threadpool_limits

from mira.storage import direct,atomic_text,staging
from .read import read,forms,ensure
from .encode import cached
from .collect import ROOT,C,digest
from .assets import LABELS


def split(i):
    ordered=[(i*4+j)%16 for j in range(16)]
    return ordered[8:],ordered[4:6],ordered[6:8],ordered[:4]


class ByteCNN(nn.Module):
    def __init__(self):
        super().__init__()
        self.embed=nn.Embedding(257,16,padding_idx=0)
        self.conv=nn.Conv1d(16,32,5,padding=2)
        self.head=nn.Sequential(nn.Dropout(.25),nn.Linear(64,8))

    def forward(self,x):
        # Crop padding only. All observed bytes in the batch are retained.
        x=x[:,:int((x!=0).sum(1).max())]
        mask=(x!=0)[:,None,:]
        z=nn.functional.gelu(self.conv(self.embed(x).transpose(1,2)))
        mean=(z*mask).sum(-1)/mask.sum(-1).clamp(min=1)
        peak=z.masked_fill(~mask,-1e6).amax(-1)
        return self.head(torch.cat([mean,peak],1))


def neural(x,y,train,valid,seed,path):
    torch.manual_seed(seed)
    net=ByteCNN() if x.dtype==torch.long else nn.Sequential(nn.Linear(x.size(1),96),nn.GELU(),nn.Dropout(.25),nn.Linear(96,len(LABELS)))
    opt=torch.optim.AdamW(net.parameters(),lr=.003)
    ids=torch.tensor(np.flatnonzero(train))
    target=torch.tensor(y,dtype=torch.long)
    for _ in range(10):
        for idx in ids[torch.randperm(len(ids))].split(64):
            opt.zero_grad()
            nn.functional.cross_entropy(net(x[idx]),target[idx]).backward()
            opt.step()
    net.eval()
    with torch.no_grad():
        result=torch.cat([net(batch) for batch in x[valid].split(64)]).numpy()
    with staging(path) as tmp:
        save_file(net.state_dict(),str(tmp))
    return result


def score(rows,emb,folder):
    keys=sorted(rows)
    native=np.array([key[0]=="native" for key in keys])
    y,p,k,d,v=np.array([key[1:] for key in keys]).T
    ok=np.array([rows[key]["ok"] for key in keys])
    views=[forms(rows[key]["text"]) for key in keys]
    behaviour=np.array([rows[key]["flags"] for key in keys],dtype=float)
    lengths=np.array([[np.log1p(len(view["raw"]))] for view in views])
    encoder=np.stack([emb[key] for key in keys])
    hx=HashingVectorizer(n_features=1024,analyzer="char",ngram_range=(1,4),lowercase=False,
                         dtype=np.float32).transform([q["raw"] for q in views])
    netx=torch.tensor(np.column_stack([hx.toarray(),behaviour]),dtype=torch.float32)
    byte_x=nn.utils.rnn.pad_sequence([torch.tensor(list(q["raw"].encode()),dtype=torch.long)+1
                                      for q in views],batch_first=True)
    shape=(4,len(keys),len(LABELS))
    results={}
    for fold in range(4):
        fitting,dev,cal,test=split(fold)
        train=native & ok & np.isin(p,fitting)
        valid=(native & np.isin(p,dev+cal+test) | (~native & np.isin(p,test))) & ok
        bases={}
        for view in views[0]:
            texts=[a[view] for a in views]
            vec=TfidfVectorizer(analyzer="char",ngram_range=(3,5),lowercase=False,max_features=8000,
                                dtype=np.float64)
            vec.fit([texts[i] for i in np.flatnonzero(train)])
            bases[view]=vec.transform(texts)
        bases["length"]=StandardScaler().fit(lengths[train]).transform(lengths)
        bases["behaviour"]=behaviour
        bases["encoder"]=encoder
        bases["joint"]=hstack([bases["raw"],bases["format"],csr_matrix(behaviour)],format="csr")
        for name,x in bases.items():
            model=LogisticRegression(alpha=1.,max_iter=500)
            model.fit(x[train],y[train])
            ensure(np.all(model.n_iter_<500) and len(model.classes_)==8,"fit not converged")
            results.setdefault(name,np.zeros(shape))[fold,valid]=model.decision_function(x[valid])
        for seed in C["seeds"]:
            name="cnn"+str(seed)
            results.setdefault(name,np.zeros(shape))[fold,valid]=neural(
                byte_x,y,train,valid,seed,folder/f"{fold}-{name}.safetensors")
            name="mlp"+str(seed)
            results.setdefault(name,np.zeros(shape))[fold,valid]=neural(
                netx,y,train,valid,seed,folder/f"{fold}-{name}.safetensors")
        print("Fold",fold,"fit",sum(train),"evaluation and development",sum(valid),flush=True)
    results["cnn"]=np.mean([results["cnn"+str(seed)] for seed in C["seeds"]],axis=0)
    results["mlp"]=np.mean([results["mlp"+str(seed)] for seed in C["seeds"]],axis=0)
    results["fusion"]=(results["raw"]+results["format"])*.5
    results["ensemble"]=(results["fusion"]+results["joint"]+results["encoder"])/3
    return results


def main():
    folder=direct(ROOT/"runs"/f"p4-{time.time_ns()}")
    folder.mkdir()
    print(folder,flush=True)
    state=dict(start=time.time(),status="started",python=platform.python_version(),
               git=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
               versions={k:version(k) for k in ("torch","transformers","numpy","scikit-learn","scipy")})
    def save():
        atomic_text(folder/"training.json",json.dumps(state,indent=2))
    save()
    try:
        rows,audit,files=read()
        state["audit"]=audit
        atomic_text(folder/"files.json",json.dumps(files,sort_keys=True))
        em={}
        for m in range(len(LABELS)):
            em.update(cached(m,rows))
        torch.set_num_threads(C["threads"])
        torch.use_deterministic_algorithms(True)
        with threadpool_limits(1,user_api="blas"):
            out=score(rows,em,folder)
        np.savez_compressed(folder/"logits.npz",**out)
        state.update(status="complete",hashes={f.name:digest(f) for f in sorted(folder.iterdir())
                                              if f.name!="training.json"})
    except Exception as exc:
        state.update(status="failed",error=type(exc).__name__)
        raise
    finally:
        state["end"]=time.time()
        save()


if __name__=="__main__":
    main()
