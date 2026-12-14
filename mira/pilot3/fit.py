"""Nested grouped fitting. Outer evaluation panels never enter fitting or calibration."""
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from scipy.sparse import hstack
from threadpoolctl import threadpool_limits
import torch
from torch import nn
from safetensors.torch import save_file
from mira.storage import staging
from mira.pilot2.network import Network,encode,C as NN
from .tasks import C,KINDS
from .verify import transitions

N=5
CODE=KINDS.index("code")


def split(fold):
    cal=[(fold+1)%10,(fold+2)%10]
    return [i for i in range(10) if i not in [fold,*cal]],cal,[fold]


def features(rows):
    keys=sorted(k for k in rows if k[3]==0)
    a,b=([rows[(*key[:3],v)] for key in keys] for v in (0,1))
    flags=lambda side:np.array([x[1].flags for x in side],dtype=float)
    shape=lambda side:np.array([x[1].shape for x in side],dtype=float)
    u,v=flags(a),flags(b)
    extra=np.array([transitions(i[1],j[1]) for i,j in zip(a,b)])
    pu,pv=shape(a),shape(b)
    ordered=np.c_[u,v]
    delta=np.c_[ordered,np.abs(v-u),u*v,extra]
    struct=np.c_[pu,pv,np.abs(pv-pu)]
    usable=np.array([[i[2],i[2] and j[2]] for i,j in zip(a,b)])
    return dict(keys=np.array(keys),text=([x[0] for x in a],[x[0] for x in b]),
                usable=usable,ordered=(u,ordered),objective=(u,delta),structure=(pu,struct),
                outcome=(u[:,3]*2+v[:,3]).astype(int))


class SharedCNN(nn.Module):
    def __init__(self):
        super().__init__()
        self.body=Network(True)
        self.body.out=nn.Identity()
        width=3*NN["features"]
        self.single=nn.Sequential(nn.Dropout(NN["dropout"]),nn.Linear(width,N))
        self.pair=nn.Sequential(nn.Dropout(NN["dropout"]),nn.Linear(2*width,N))

    def forward(self,x):
        a,b=self.body(x.flatten(0,1)).reshape(len(x),2,-1).unbind(1)
        return self.single(a),self.pair(torch.cat([a,b],dim=1))


def neural(x,y,train,test,seed,path):
    torch.manual_seed(seed)
    net=SharedCNN()
    opt=torch.optim.AdamW(net.parameters(),lr=NN["lr"])
    indices=torch.tensor(np.flatnonzero(train))
    target=torch.tensor(y,dtype=torch.long)
    for _ in range(NN["epochs"]):
        for idx in indices[torch.randperm(len(indices))].split(NN["batch"]):
            opt.zero_grad()
            a,b=net(x[idx])
            loss=(nn.functional.cross_entropy(a,target[idx])+nn.functional.cross_entropy(b,target[idx]))/2
            loss.backward()
            opt.step()
    net.eval()
    with torch.inference_mode():
        pred=np.stack([t.numpy() for t in net(x[test])],axis=1)
    with staging(path) as tmp:
        save_file(net.state_dict(),str(tmp))
    return pred


def fit(f,emb,folder):
    torch.set_num_threads(4)
    torch.use_deterministic_algorithms(True)
    y,p,k,_=f["keys"].T
    a,b=f["text"]
    x=torch.stack([encode(t,NN["limit"]) for t in (a,b)],dim=1)
    single=emb[::2]
    both=np.c_[single,emb[1::2]]
    cnn_names=[f"cnn{seed}" for seed in C["seeds"]]
    methods=["length","char","ordered","objective","structure","behaviour","combined","encoder",*cnn_names]
    # axis order: outer fold, model, panel, task, single/pair, class
    out={m:np.zeros((10,5,10,8,2,5)) for m in methods}
    with threadpool_limits(1,user_api="blas"):
        for fold in range(10):
            train,cal,test=split(fold)
            tr=np.isin(p,train)
            va=np.isin(p,cal+test)
            for j in (0,1):
                use=tr & f["usable"][:,j]
                vec=TfidfVectorizer(analyzer="char",ngram_range=(3,5),lowercase=False)
                vec.fit([a[i] for i in np.flatnonzero(use)]+([b[i] for i in np.flatnonzero(use)] if j else []))
                tf=vec.transform(a)
                lengths=np.array([[len(t)] for t in a])
                if j:
                    tf=hstack([tf,vec.transform(b)],format="csr")
                    lengths=np.c_[lengths,[len(t) for t in b]]
                lengths=StandardScaler().fit(lengths[use]).transform(lengths)
                obj=f["objective"][j]
                struct=f["structure"][j]
                behaviour=np.c_[obj,struct]
                views={"length":lengths,"char":tf,"ordered":f["ordered"][j],"objective":obj,
                       "structure":struct,"behaviour":behaviour,"combined":hstack([tf,behaviour],format="csr"),
                       "encoder":both if j else single}
                for name,view in views.items():
                    select=use & (k==CODE) if name=="structure" else use
                    apply=va & f["usable"][:,j]
                    if name=="structure":
                        apply &= k==CODE
                    model=LogisticRegression(alpha=1.,max_iter=500).fit(view[select],y[select])
                    if len(model.classes_)!=N:
                        raise ValueError("missing training class")
                    out[name][fold].reshape(-1,2,N)[apply,j,:]=model.decision_function(view[apply])
            for name,seed in zip(cnn_names,C["seeds"]):
                pred=neural(x,y,tr & f["usable"][:,1],va,seed,folder/f"{name}-{fold}.safetensors")
                out[name][fold].reshape(-1,2,N)[va]=pred*f["usable"][va,:,None]
            print("fitted",fold,flush=True)
    out["fusion"]=(out["char"]+out["behaviour"]+out["encoder"])/3
    out["cnn_mean"]=np.mean([out[n] for n in cnn_names],axis=0)
    return out
