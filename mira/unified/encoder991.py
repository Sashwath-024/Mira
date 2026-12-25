"""Two epochs for the 970 encoder with open pool paragraphs, a version loss and a company loss. See research/study991.md."""
import random,time
import numpy as np
from . import encoder963 as en,encoder965 as e5,encoder970 as e7,bank970,collect991 as c1,collect990 as c0
from .train962 import K,FAM,target,torch,nn,F
from .bank966 import texts
from .collect969 import company
CKPT=en.ENC/"tuned991.pt"

def training():
    rel=lambda m:m if target(m)==K else ""
    more=[(t,target(m),s,rel(m)) for role,split,g,s,m,tok,kind,t in texts() if split=="train" and role!="held"]
    more+=[(r[7],target(r[4]),r[2],rel(r[4])) for r in bank970.rows("train")]
    more+=[(r[7],target(r[4]),r[3],rel(r[4])) for r in c0.rows("train") if r[0]!="held"]
    more+=[(r[7],-1 if r[4]=="qwen3.8-max-undated" else target(r[4]),"ntl",rel(r[4])) for r in c1.rows("pool") if r[1]=="train"]
    rows,w=e5.training(30000,more)
    c=[int(FAM[y]) if 0<=y<K else -1 if s in ("trace","team") or not g else company(g) for _,y,s,g in rows]
    return rows,w,np.array(c)

def train(epochs=2,bs=24,rate=3e-5):
    random.seed(991);torch.manual_seed(991);rows,w,c=training();y=np.array([r[1] for r in rows]);seqs=en.tok([r[0] for r in rows]);print(len(rows),"rows, company known",int((c>=0).sum()),flush=True)
    m=en.Model();m.load_state_dict(torch.load(e7.CKPT,weights_only=True));m=m.cuda()
    for n,p in m.body.named_parameters():p.requires_grad_(not ("embeddings" in n or any(f"layers.{i}." in n for i in range(8))))
    body=[p for n,p in m.named_parameters() if n.startswith("body") and p.requires_grad];head=[p for n,p in m.named_parameters() if not n.startswith("body")]
    opt=torch.optim.AdamW([dict(params=body,lr=rate),dict(params=head,lr=rate*20)],weight_decay=.02,fused=True);total=epochs*(len(rows)//bs)
    sch=torch.optim.lr_scheduler.OneCycleLR(opt,[rate,rate*20],total_steps=total+epochs,pct_start=.08);t0=time.time();step=0
    for e in range(epochs):
        # Batches hold replies of similar length, so short paragraphs are not padded to 256.
        rng=np.random.default_rng(e);order=rng.permutation(len(rows));order=np.concatenate([a[np.argsort([len(seqs[j]) for j in a],kind="stable")] for a in np.array_split(order,len(rows)//(bs*50))]);order=order[:len(order)//bs*bs].reshape(-1,bs);rng.shuffle(order);tot=0.;m.train()
        for i,ix in enumerate(order):
            cut=[]
            for j in ix:
                s=seqs[j];n=min(len(s),random.choice((64,128,en.LEN,en.LEN)));a=random.choice((0,random.randint(0,len(s)-n)));cut.append(s[a:a+n])
            ids,mask=en.batch(cut);yy=torch.as_tensor(y[ix]).cuda();cc=torch.as_tensor(c[ix]).cuda();ww=torch.as_tensor(w[ix],dtype=torch.float32).cuda()
            with torch.autocast("cuda",dtype=torch.bfloat16):v,f=m(ids,mask)
            loss=((F.cross_entropy(v.float(),yy,reduction="none",label_smoothing=.03,ignore_index=-1)+.5*F.cross_entropy(f.float(),cc,reduction="none",ignore_index=-1))*ww).mean()
            opt.zero_grad(set_to_none=True);loss.backward();nn.utils.clip_grad_norm_(m.parameters(),1.);opt.step();sch.step();tot+=float(loss.detach());step+=1
            if step%200==0:print(e,step,total,round(tot/(i+1),3),f"{time.time()-t0:.0f}s",flush=True)
        torch.save(m.state_dict(),CKPT)
    print("done",flush=True)
if __name__=="__main__":train()
