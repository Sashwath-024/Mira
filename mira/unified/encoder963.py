"""Fine-tune a cased Apache-2.0 encoder on masked replies. Random passages in training, three windows at test."""
import gzip,json,os,random,sys,time
os.environ["USE_HUB_KERNELS"]="NO"  # Never fetch or run model code from the hub.
from collections import Counter
import numpy as np
from . import roster962 as ro
from .train962 import K,FAM,ROOT,target,torch,nn,F
from .bank962 import load,OUT
from .collect963 import RAW
from transformers import AutoModel,AutoTokenizer
ENC=ROOT/"data/encoder963";CKPT=ENC/"tuned963.pt";LEN=256
torch.set_float32_matmul_precision("high")

def bench():
    with gzip.open(RAW/"text963.jsonl.gz","rt",encoding="utf-8") as f:return [json.loads(l) for l in f]

def training(cap=450):
    rows=[]
    for p in sorted(OUT.glob("*.jsonl.gz")):
        kind="known" if p.name.startswith("known_") else "neg_train" if p.name.startswith("neg_train_") else None
        if not kind:continue
        name=p.name.removesuffix(".jsonl.gz")[len(kind)+1:];y=target(name) if kind=="known" else K
        a=[r[3] for r in load(p) if r[0]=="train"]
        if y==K:a=a[:cap]
        rows+=[(t,y,"speech",name) for t in a]
    for role,s,q,e,name,tok,t in bench():
        if s in ("train","v1") and role in ("known","outside"):rows.append((t,target(name),"bench",name if role=="outside" else ""))
    n=Counter((y,s,g) for _,y,s,g in rows)
    share={k:min(1.,(v/60)**.5) for k,v in n.items()};tot=Counter()
    for (y,s,g),v in share.items():tot[y]+=v
    w=np.array([share[y,s,g]/(tot[y]*n[y,s,g])*(6 if y==K else 1) for _,y,s,g in rows])
    return rows,(w/w.mean()).clip(0,6)

class Model(nn.Module):
    def __init__(self):
        super().__init__()
        self.body=AutoModel.from_pretrained(ENC,use_safetensors=True,attn_implementation="sdpa")
        d=self.body.config.hidden_size
        self.drop=nn.Dropout(.1);self.version=nn.Linear(2*d,K+1);self.family=nn.Linear(2*d,len(ro.FAMILIES)+1)
    def forward(self,ids,mask):
        h=self.body(input_ids=ids,attention_mask=mask).last_hidden_state.float();m=mask[...,None]
        z=torch.cat((h[:,0],(h*m).sum(1)/m.sum(1)),1);z=self.drop(z)
        return self.version(z),self.family(z)

TOK=None
def tok(ts):
    global TOK
    TOK=TOK or AutoTokenizer.from_pretrained(ENC)
    return TOK(ts,add_special_tokens=False,truncation=False)["input_ids"]

def batch(seqs):
    n=max(map(len,seqs))+2;n=(n+15)//16*16
    ids=torch.full((len(seqs),n),TOK.pad_token_id);mask=torch.zeros((len(seqs),n),dtype=torch.long)
    for i,s in enumerate(seqs):
        s=[TOK.cls_token_id,*s,TOK.sep_token_id];ids[i,:len(s)]=torch.tensor(s);mask[i,:len(s)]=1
    return ids.cuda(non_blocking=True),mask.cuda(non_blocking=True)

def train(epochs=3,bs=24,rate=5e-5,data=training,start=None,ckpt=CKPT):
    random.seed(963);torch.manual_seed(963)
    rows,w=data();seqs=tok([r[0] for r in rows]);y=np.array([r[1] for r in rows])
    print(len(rows),"rows",flush=True)
    m=Model()
    if start:m.load_state_dict(torch.load(start,weights_only=True))
    m=m.cuda()
    # The lowest eight layers stay fixed so training fits a 6 GB card.
    for n,p in m.body.named_parameters():p.requires_grad_(not ("embeddings" in n or any(f"layers.{i}." in n for i in range(8))))
    body=[p for n,p in m.named_parameters() if n.startswith("body") and p.requires_grad];head=[p for n,p in m.named_parameters() if not n.startswith("body")]
    opt=torch.optim.AdamW([dict(params=body,lr=rate),dict(params=head,lr=rate*20)],weight_decay=.02,fused=True)
    total=epochs*(len(rows)//bs);sch=torch.optim.lr_scheduler.OneCycleLR(opt,[rate,rate*20],total_steps=total+epochs,pct_start=.08)
    fam=torch.as_tensor(FAM).cuda();t0=time.time();step=0
    for e in range(epochs):
        order=np.random.default_rng(e).permutation(len(rows));tot=0.;m.train()
        for i in range(0,len(rows)-bs+1,bs):
            ix=order[i:i+bs];cut=[]
            for j in ix:
                s=seqs[j];n=min(len(s),random.choice((64,128,LEN,LEN)))
                a=random.choice((0,random.randint(0,len(s)-n)));cut.append(s[a:a+n])
            ids,mask=batch(cut);yy=torch.as_tensor(y[ix]).cuda();ww=torch.as_tensor(w[ix],dtype=torch.float32).cuda()
            with torch.autocast("cuda",dtype=torch.bfloat16):v,f=m(ids,mask)
            loss=((F.cross_entropy(v.float(),yy,reduction="none",label_smoothing=.03)+.3*F.cross_entropy(f.float(),fam[yy],reduction="none"))*ww).mean()
            opt.zero_grad(set_to_none=True);loss.backward();nn.utils.clip_grad_norm_(m.parameters(),1.);opt.step();sch.step()
            tot+=float(loss.detach());step+=1
            if step%200==0:print(e,step,total,round(tot/(i//bs+1),3),f"{time.time()-t0:.0f}s",flush=True)
        torch.save(m.state_dict(),ckpt)
    print("done",flush=True)

def predict(ts,m,bs=64):
    """Mean log probabilities over up to three evenly spaced windows."""
    seqs=tok(ts);jobs=[]
    for i,s in enumerate(seqs):
        k=min(3,max(1,-(-len(s)//LEN)))
        for a in {int(x) for x in np.linspace(0,max(0,len(s)-LEN),k)}:jobs.append((i,s[a:a+LEN]))
    jobs.sort(key=lambda j:-len(j[1]));out=np.zeros((len(ts),K+1));n=np.zeros(len(ts));m.eval()
    with torch.no_grad(),torch.autocast("cuda",dtype=torch.bfloat16):
        for i in range(0,len(jobs),bs):
            b=jobs[i:i+bs];ids,mask=batch([s for _,s in b])
            lp=m(ids,mask)[0].float().log_softmax(1).cpu().numpy()
            for (j,_),p in zip(b,lp):out[j]+=p;n[j]+=1
    return (out/n[:,None]).astype(np.float32)

def trained(ckpt=CKPT):
    m=Model();m.load_state_dict(torch.load(ckpt,weights_only=True));return m.cuda().eval()
if __name__=="__main__":train()
