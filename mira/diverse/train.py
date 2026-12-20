"""Continue the existing noncommercial adapters on balanced paired instructions."""
from mira.atlas.gpu import setup,torch
from mira.atlas.network import Model,batch,K,score
from mira.atlas.infer import restore,folder
from mira.atlas.evaluate import RESULT
from .data import SEED,ROOT,REPORT,rows,ensure,save,file,digest,direct
from collections import defaultdict
import time,math,random,subprocess


def groups():
    data={"alpaca":defaultdict(lambda:[[] for _ in range(K)]),"maa":defaultdict(lambda:[[] for _ in range(K)])}
    for r in rows():
        if r[0]=="train" and (r[1]=="alpaca" or (r[1]=="maa" and r[6]=="base")):
            data[r[1]][r[4]][r[5]].append(r[8])
    a,b=[list(d.values()) for d in data.values()]
    ensure(all(all(g) for g in a+b) and len(b)>=len(a)>400,"pairing")
    return a,b


def main():
    setup()
    run=direct(ROOT/"runs"/f"diverse-{time.time_ns()}")
    run.mkdir()
    print(run.name,flush=True)
    a,b=groups()
    prior=file(RESULT)
    parent=folder(prior["run"])
    ensure(digest(parent/"epoch3.safetensors")==prior["hashes"]["epoch3.safetensors"],"parent")
    model=restore(parent,"cuda").train()
    params=list(model.trained().values())
    opt=torch.optim.AdamW(params,lr=1e-4,weight_decay=.01,fused=True)
    n=math.ceil(len(a)*2/16)
    total=n*3
    warm=math.ceil(total*.05)
    meta=dict(data=digest(REPORT),git=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
              parent=prior["run"],torch=torch.__version__,device=torch.cuda.get_device_name(),paired=len(a),
              trainable=sum(p.numel() for p in params),seed=SEED,epochs=[],cost=0)
    save(run/"start.json",meta)
    start=time.monotonic()
    random.Random(SEED).shuffle(b)
    for epoch in range(3):
        order=a+[b[i%len(b)] for i in range(epoch*len(a),(epoch+1)*len(a))]
        random.Random(SEED+epoch).shuffle(order)
        losses=[]
        for j in range(n):
            step=epoch*n+j+1
            opt.param_groups[0]["lr"]=1e-4*(step/warm if step<=warm else .5*(1+math.cos(math.pi*(step-warm)/(total-warm))))
            subset=order[j*16:(j+1)*16]
            opt.zero_grad(set_to_none=True)
            loss=0.
            for m in range(K):
                ids=batch([v[m][epoch%len(v[m])] for v in subset],"cuda")
                term=-(model(ids,m).sum(1)/(ids>=0).sum(1)).mean()/K
                term.backward()
                loss=loss+term.detach()
            torch.nn.utils.clip_grad_norm_(params,1.,error_if_nonfinite=True)
            opt.step()
            losses.append(float(loss))
            if step%20==0 or step==1:
                print(step,round(losses[-1],4),round(time.monotonic()-start,1),flush=True)
        p=run/f"epoch{epoch+1}.safetensors"
        model.store(p)
        meta["epochs"].append(dict(sha=digest(p),loss=sum(losses)/n,seconds=time.monotonic()-start))
        save(run/f"epoch{epoch+1}.json",meta)
    model.eval()
    check=batch([v[0][0] for v in a[:3]],"cuda")
    before=score(model,check)
    model.restore(p)
    for x,y in zip(before,score(model,check)):
        torch.testing.assert_close(x,y,rtol=0,atol=0)
    save(run/"trained.json",meta)
    print(meta["epochs"])


if __name__=="__main__":
    main()
