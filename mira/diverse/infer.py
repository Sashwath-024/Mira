"""Neural scores for frozen baselines and balanced updates. No outcome selection."""
from mira.atlas.gpu import setup,torch
from mira.atlas.network import Model,batch,score
from mira.atlas.infer import restore,folder as old_folder
from mira.atlas.evaluate import RESULT
from .linear import folder
from .data import rows,ensure,digest,file,save,REPORT
from mira.storage import staging
import numpy as np
import sys,time


def load_new(run):
    a=file(run/"trained.json")
    p=run/"epoch3.safetensors"
    ensure(a["data"]==digest(REPORT) and len(a["epochs"])==3 and a["epochs"][-1]["sha"]==digest(p),"checkpoint")
    model=Model("cuda").eval()
    model.restore(p)
    return model


def infer(run,mode):
    path=run/(mode+".npy")
    dataset=[r for r in rows() if r[0]!="train"]
    size=len(dataset)
    buf=np.zeros((2,size,5),np.float32)
    # Old validation rows need no predictions. Reuse the old domain scores after checking row order.
    ids=list(range(size))
    if mode=="prior":
        from mira.atlas.data import rows as oldrows
        a=file(RESULT)
        old=old_folder(a["run"])
        model=restore(old,"cuda")
        origin=old/"neural.npy"
        ensure(digest(origin)==a["hashes"]["neural.npy"],"old decisions")
        src=[r for r in oldrows() if r[0]!="train"]
        prev=[i for i,r in enumerate(src) if r[0]=="domain"]
        now=[i for i,r in enumerate(dataset) if r[0]=="domain"]
        ensure(len(prev)==len(now)==1500 and all(src[i][5]==dataset[j][7] and src[i][4]==dataset[j][5]
               for i,j in zip(prev,now)),"order")
        buf[:,now]=np.load(origin,allow_pickle=False)[:,prev]
        ids=[i for i,r in enumerate(dataset) if r[0] not in ("dev","cal","domain")]
    else:
        model=load_new(run)
    ids.sort(key=lambda i:len(dataset[i][8]))
    # Resume complete score chunks only, with checkpoint and dataset validation.
    manifest=dict(data=digest(REPORT),mode=mode,weights=digest((old if mode=="prior" else run)/"epoch3.safetensors"))
    start=time.monotonic()
    for k in range(0,len(ids),800):
        chunk=ids[k:k+800]
        dst=run/f"{mode}-{k}.npy"
        key=dst.with_suffix(".json")
        if key.exists():
            ensure(file(key)==dict(**manifest,sha=digest(dst)),"chunk drift")
            buf[:,chunk]=np.load(dst,allow_pickle=False)
            continue
        for j in range(0,len(chunk),16):
            ix=chunk[j:j+16]
            t=batch([dataset[i][8] for i in ix],"cuda")
            out=torch.stack(score(model,t))
            if j==0:
                torch.testing.assert_close(out,torch.stack(score(model,t)),rtol=0,atol=0)
            buf[:,ix]=out.cpu().numpy()
        with staging(dst) as tmp:
            with tmp.open("wb") as f:
                np.save(f,buf[:,chunk],allow_pickle=False)
        save(key,dict(**manifest,sha=digest(dst)))
        print(mode,k+len(chunk),len(ids),round(time.monotonic()-start,1),flush=True)
    ensure(np.isfinite(buf).all(),"nonfinite")
    if path.exists():
        np.testing.assert_array_equal(buf,np.load(path,allow_pickle=False))
    else:
        with staging(path) as tmp:
            with tmp.open("wb") as f:
                np.save(f,buf,allow_pickle=False)
        save(run/(mode+".json"),dict(**manifest,sha=digest(path)))


if __name__=="__main__":
    setup()
    run=folder(sys.argv[1])
    for name in ("prior","updated"):
        infer(run,name)
        torch.cuda.empty_cache()
