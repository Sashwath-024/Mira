"""Reproduce source-order neural batches for the previously reported Mer evaluation."""
from mira.atlas.gpu import setup,torch
from mira.atlas.infer import folder as old_folder,restore
from mira.atlas.network import batch,score
from .infer import load_new
from .fusion import rows,ensure,digest,save,file,folder,PRIOR,np,REPORT
from mira.single.external import BASE
import sys,gc


def main(run):
    setup()
    from .data import clean
    data=[r for r in rows() if r[0]=="mer"]
    original=[clean(t) for row in file(BASE/"external.json")["answers"] for t in row[1:]]
    ensure(len(data)==465 and [r[7] for r in data]==original,"source order")
    for name in ("prior","updated"):
        model=restore(old_folder(file(PRIOR)["run"]),"cuda") if name=="prior" else load_new(run)
        out=[]
        for i in range(0,len(data),16):
            out.append(torch.stack(score(model,batch([r[8] for r in data[i:i+16]],"cuda"))).cpu().numpy())
        a=np.concatenate(out,axis=1)
        path=run/f"mer-{name}.npy"
        if path.exists():
            np.testing.assert_array_equal(a,np.load(path,allow_pickle=False))
        else:
            np.save(path,a,allow_pickle=False)
            save(path.with_suffix(".json"),dict(sha=digest(path),data=digest(REPORT),mode="mer-"+name))
        print(name,a.shape,flush=True)
        del model
        gc.collect()
        torch.cuda.empty_cache()


if __name__=="__main__":
    main(folder(sys.argv[1]))
