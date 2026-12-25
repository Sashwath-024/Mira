"""A larger encoder with company weights of its own. Safe to stop: training resumes from the last saved state. See research/study992.md."""
import json,random,sys,time
from collections import Counter
import numpy as np
from . import encoder963 as en,encoder965 as e5,encoder991 as e1,collect991 as c1
from .train962 import K,FAM,ROOT,target,torch,nn,F
from .collect969 import company
from transformers import AutoModel
DIR=ROOT/"data/encoder992";CKPT=DIR/"tuned992.pt";STATE=DIR/"state992.pt";FROZEN=14;MICRO=8;KEEP=45000
SAME=("ntl:kirderf/","ntl:tongyuexiao/")  # Uploads that share answers with the exposed 991 final.

class Model(nn.Module):
    def __init__(self):
        super().__init__();self.body=AutoModel.from_pretrained(DIR,use_safetensors=True,attn_implementation="sdpa")
        d=self.body.config.hidden_size;self.drop=nn.Dropout(.1);self.version=nn.Linear(2*d,K+1);self.family=nn.Linear(2*d,7)
    def forward(self,ids,mask):
        h=self.body(input_ids=ids,attention_mask=mask).last_hidden_state.float();m=mask[...,None]
        z=self.drop(torch.cat((h[:,0],(h*m).sum(1)/m.sum(1)),1));return self.version(z),self.family(z)

def training():
    """The 991 rows without the final's own publishers, a larger earlier sample, and separate version and company weights."""
    out={" ".join(r[7].split()) for r in c1.rows("pool") if r[1]=="train" and r[3].startswith(SAME)};keep=e5.training
    e5.training=lambda k,more:keep(KEEP,[r for r in more if not (r[2]=="ntl" and " ".join(r[0].split()) in out)])
    try:rows,w,c=e1.training()
    finally:e5.training=keep
    key=[(int(k),s,int(y),g) for k,(_,y,s,g) in zip(c,rows)];n=Counter(k for k in key if k[0]>=0);share={k:min(1.,(v/40)**.5) for k,v in n.items()};tot=Counter()
    for k,v in share.items():tot[k[0]]+=v
    v=np.array([share[k]/(tot[k[0]]*n[k]) if k[0]>=0 else 0. for k in key]);return rows,w,c,(v/v[v>0].mean()).clip(0,6)

def train(epochs=2,bs=24,rate=3e-5,limit=None):
    random.seed(992);torch.manual_seed(992);rows,w,c,wc=training();y=np.array([r[1] for r in rows]);seqs=en.tok([r[0] for r in rows]);print(len(rows),"rows; company weight",{int(k):round(float(wc[c==k].sum()/wc.sum()),3) for k in range(7)},flush=True)
    m=Model()
    for a,p in m.body.named_parameters():
        p.requires_grad_(not ("embeddings" in a or any(f"layers.{i}." in a for i in range(FROZEN))))
        if not p.requires_grad:p.data=p.data.to(torch.bfloat16)
    m=m.cuda();body=[p for a,p in m.named_parameters() if a.startswith("body") and p.requires_grad];head=[p for a,p in m.named_parameters() if not a.startswith("body")]
    opt=torch.optim.AdamW([dict(params=body,lr=rate),dict(params=head,lr=rate*20)],weight_decay=.02,fused=True);plan=[]
    for e in range(epochs):
        rng=np.random.default_rng(e);o=rng.permutation(len(rows));o=np.concatenate([a[np.argsort([len(seqs[j]) for j in a],kind="stable")] for a in np.array_split(o,len(rows)//(bs*50))]);o=o[:len(o)//bs*bs].reshape(-1,bs);rng.shuffle(o);plan+=list(o)
    sch=torch.optim.lr_scheduler.OneCycleLR(opt,[rate,rate*20],total_steps=len(plan)+1,pct_start=.08);start=0
    if STATE.exists() and not limit:
        s=torch.load(STATE,weights_only=True,map_location="cpu");m.load_state_dict(s["model"]);opt.load_state_dict(s["opt"]);sch.load_state_dict(s["sch"]);start=s["step"];print("resumed at",start,flush=True)
    t0=time.time();tot=0.;m.train()
    for step,ix in enumerate(plan[:limit]):
        if step<start:continue
        cut=[];rnd=random.Random(992000000+step)
        for j in ix:
            s=seqs[j];n=min(len(s),rnd.choice((64,128,en.LEN,en.LEN)));a=rnd.choice((0,rnd.randint(0,len(s)-n)));cut.append(s[a:a+n])
        opt.zero_grad(set_to_none=True);order=sorted(range(bs),key=lambda j:len(cut[j]))
        for q in range(0,bs,MICRO):
            o=order[q:q+MICRO];ids,mask=en.batch([cut[j] for j in o]);J=ix[o];yy=torch.as_tensor(y[J]).cuda();cc=torch.as_tensor(c[J]).cuda();ww=torch.as_tensor(w[J],dtype=torch.float32).cuda();wf=torch.as_tensor(wc[J],dtype=torch.float32).cuda()
            with torch.autocast("cuda",dtype=torch.bfloat16):v,f=m(ids,mask)
            loss=(F.cross_entropy(v.float(),yy,reduction="none",label_smoothing=.03,ignore_index=-1)*ww+.5*F.cross_entropy(f.float(),cc,reduction="none",ignore_index=-1)*wf).sum()/bs;loss.backward();tot+=float(loss.detach())
        nn.utils.clip_grad_norm_(m.parameters(),1.);opt.step();sch.step();k=step+1
        if k%200==0 or limit and k%20==0:print(k,len(plan),round(tot/(k-start),3),f"{time.time()-t0:.0f}s",f"{torch.cuda.max_memory_reserved()/1e9:.1f}GB",flush=True)
        if k%2000==0 and not limit:
            tmp=STATE.with_suffix(".tmp");torch.save(dict(model=m.state_dict(),opt=opt.state_dict(),sch=sch.state_dict(),step=k),tmp);tmp.replace(STATE);print("saved",k,flush=True)
    if not limit:torch.save(m.state_dict(),CKPT);print("done",flush=True)
if __name__=="__main__":train(limit=120 if "--try" in sys.argv else None)
