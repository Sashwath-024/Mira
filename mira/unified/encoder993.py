"""Continue the 991 encoder on replies with and without formatting marks. Resumes from the last saved state. See research/study993.md."""
import random,sys,time
import numpy as np
from . import encoder963 as en,encoder991 as e1
from .plain993 import OUT,plain
from .train962 import torch,nn,F
CKPT=en.ENC/"tuned993.pt";STATE=OUT/"state993.pt"

def train(epochs=2,bs=24,rate=3e-5,limit=None,data=e1.training,start_from=e1.CKPT,ckpt=CKPT,state=STATE,company_weights=None,copies=True):
    OUT.mkdir(parents=True,exist_ok=True);random.seed(993);torch.manual_seed(993);rows,w,c=data();wc=w if company_weights is None else company_weights(rows,c);y=np.array([r[1] for r in rows]);ts=[r[0] for r in rows];ps=[plain(t) for t in ts];both=np.array([copies and a!=b and len(b)>40 for a,b in zip(ts,ps)])
    seqs=en.tok(ts);alt=en.tok([b if q else "x" for b,q in zip(ps,both)]);print(len(rows),"rows, with marks",int(both.sum()),flush=True)
    m=en.Model();m.load_state_dict(torch.load(start_from,weights_only=True));m=m.cuda()
    for n,p in m.body.named_parameters():p.requires_grad_(not ("embeddings" in n or any(f"layers.{i}." in n for i in range(8))))
    body=[p for n,p in m.named_parameters() if n.startswith("body") and p.requires_grad];head=[p for n,p in m.named_parameters() if not n.startswith("body")]
    opt=torch.optim.AdamW([dict(params=body,lr=rate),dict(params=head,lr=rate*20)],weight_decay=.02,fused=True);plan=[]
    for e in range(epochs):
        rng=np.random.default_rng(993+e);o=rng.permutation(len(rows));o=np.concatenate([a[np.argsort([len(seqs[j]) for j in a],kind="stable")] for a in np.array_split(o,len(rows)//(bs*50))]);o=o[:len(o)//bs*bs].reshape(-1,bs);rng.shuffle(o);plan+=list(o)
    sch=torch.optim.lr_scheduler.OneCycleLR(opt,[rate,rate*20],total_steps=len(plan)+1,pct_start=.08);start=0
    if state.exists() and not limit:
        s=torch.load(state,weights_only=True,map_location="cpu");m.load_state_dict(s["model"]);opt.load_state_dict(s["opt"]);sch.load_state_dict(s["sch"]);start=s["step"];print("resumed at",start,flush=True)
    t0=time.time();tot=0.;m.train()
    for step,ix in enumerate(plan[:limit]):
        if step<start:continue
        cut=[];rnd=random.Random(993000000+step)
        for j in ix:
            s=alt[j] if both[j] and rnd.random()<.5 else seqs[j];n=min(len(s),rnd.choice((64,128,en.LEN,en.LEN)));a=rnd.choice((0,rnd.randint(0,len(s)-n)));cut.append(s[a:a+n])
        ids,mask=en.batch(cut);yy=torch.as_tensor(y[ix]).cuda();cc=torch.as_tensor(c[ix]).cuda();ww=torch.as_tensor(w[ix],dtype=torch.float32).cuda();wf=torch.as_tensor(wc[ix],dtype=torch.float32).cuda()
        with torch.autocast("cuda",dtype=torch.bfloat16):v,f=m(ids,mask)
        loss=(F.cross_entropy(v.float(),yy,reduction="none",label_smoothing=.03,ignore_index=-1)*ww+.5*F.cross_entropy(f.float(),cc,reduction="none",ignore_index=-1)*wf).mean()
        opt.zero_grad(set_to_none=True);loss.backward();nn.utils.clip_grad_norm_(m.parameters(),1.);opt.step();sch.step();tot+=float(loss.detach());k=step+1
        if k%200==0 or limit and k%20==0:print(k,len(plan),round(tot/(k-start),3),f"{time.time()-t0:.0f}s",f"{torch.cuda.max_memory_reserved()/1e9:.1f}GB",flush=True)
        if k%2000==0 and not limit:
            tmp=state.with_suffix(".tmp");torch.save(dict(model=m.state_dict(),opt=opt.state_dict(),sch=sch.state_dict(),step=k),tmp);tmp.replace(state);print("saved",k,flush=True)
    if not limit:torch.save(m.state_dict(),ckpt);print("done",flush=True)
if __name__=="__main__":train(limit=60 if "--try" in sys.argv else None)
