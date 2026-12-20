"""Verify and score the held-out rows without fitting. Save predictions only."""
from .gpu import setup,torch
import numpy as np
import sys,re,time
from .network import Model,batch,score
from .data import ROOT,rows,ensure,digest,REPORT,file,save
from mira.storage import direct,staging


def folder(name):
    ensure(re.fullmatch(r"atlas-[0-9]+",name),"run")
    return direct(ROOT/"runs"/name)


def restore(run,device):
    meta=file(run/"trained.json")
    ensure(meta["data"]==digest(REPORT) and len(meta["epochs"])==3,"training receipt")
    p=direct(run/"epoch3.safetensors")
    ensure(digest(p)==meta["epochs"][2]["sha"],"checkpoint")
    model=Model(device).eval()
    model.restore(p)
    return model


def main(run):
    setup()
    model=restore(run,"cuda")
    seq=[r[6] for r in rows() if r[0]!="train"]
    ids=sorted(range(len(seq)),key=lambda i:len(seq[i]))
    scores=np.zeros((2,len(seq),5),np.float32)
    start=time.monotonic()
    for i in range(0,len(ids),16):
        idx=ids[i:i+16]
        v=batch([seq[j] for j in idx],"cuda")
        out=torch.stack(score(model,v))
        if i in (0,1600,4800):
            torch.testing.assert_close(out,torch.stack(score(model,v)),atol=0,rtol=0)
        scores[:,idx]=out.cpu().numpy()
        if i%800==0:
            print(i,round(time.monotonic()-start,1),flush=True)
    ensure(np.isfinite(scores).all(),"scores")
    path=run/"neural.npy"
    if path.exists():
        np.testing.assert_array_equal(scores,np.load(path,allow_pickle=False))
    else:
        with staging(path) as tmp:
            with tmp.open("wb") as f:
                np.save(f,scores,allow_pickle=False)
        save(run/"neural.json",dict(sha=digest(path),trained=digest(run/"trained.json")))
    print(scores.shape,time.monotonic()-start)


if __name__=="__main__":
    main(folder(sys.argv[1]))
