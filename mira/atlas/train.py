"""Fixed, balanced source microbatches. No access to assessment outcomes."""
from .gpu import setup,torch
from .network import Model,batch,K
from .data import rows,ensure,ROOT,REPORT,digest,save
from mira.storage import direct
import time,math,subprocess,platform,random


def main():
    setup()
    run=direct(ROOT/"runs"/f"atlas-{time.time_ns()}")
    run.mkdir()
    print(run.name,flush=True)
    train=[r for r in rows() if r[0]=="train"]
    ensure(len(train)==5000 and all(r[4]==i%K and r[6] for i,r in enumerate(train)),"paired")
    model=Model("cuda").train()
    params=list(model.trained().values())
    opt=torch.optim.AdamW(params,lr=1e-4,weight_decay=.01,fused=True)
    n=math.ceil(len(train)/80)
    total=n*3
    warm=math.ceil(total*.05)
    meta=dict(data=digest(REPORT),git=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
              python=platform.python_version(),torch=torch.__version__,device=torch.cuda.get_device_name(),
              trainable=sum(p.numel() for p in params),seed=42,epochs=[],cost=0)
    save(run/"start.json",meta)
    start=time.monotonic()
    for epoch in range(3):
        order=list(range(len(train)//K))
        random.Random(42+epoch).shuffle(order)
        losses=[]
        for j in range(n):
            step=epoch*n+j+1
            opt.param_groups[0]["lr"]=1e-4*(step/warm if step<=warm else .5*(1+math.cos(math.pi*(step-warm)/(total-warm))))
            indices=order[j*16:(j+1)*16]
            opt.zero_grad(set_to_none=True)
            loss=0.
            for source in range(K):
                ids=batch([train[i*K+source][6] for i in indices],"cuda")
                term=-(model(ids,source).sum(1)/(ids>=0).sum(1)).mean()/K
                term.backward()
                loss=loss+term.detach()
            torch.nn.utils.clip_grad_norm_(params,1.,error_if_nonfinite=True)
            opt.step()
            losses.append(float(loss))
            if step%10==0 or step==1:
                print(step,round(losses[-1],4),round(time.monotonic()-start,1),torch.cuda.max_memory_allocated()//2**20,flush=True)
        p=run/f"epoch{epoch+1}.safetensors"
        model.store(p)
        meta["epochs"].append(dict(sha=digest(p),loss=sum(losses)/n,seconds=time.monotonic()-start))
        save(run/f"epoch{epoch+1}.json",meta)
    model.eval()
    from .network import score
    check=batch([r[6] for r in train[:3]],"cuda")
    before=score(model,check)
    model.restore(p)
    for a,b in zip(before,score(model,check)):
        torch.testing.assert_close(a,b,rtol=0,atol=0)
    save(run/"trained.json",meta)
    print(meta["epochs"])


if __name__=="__main__":
    main()
