"""Post-result single-item inference check, including inputs below the display limit."""
from mira.atlas.gpu import setup,torch
from mira.atlas.infer import folder as old_folder,restore
from mira.atlas.evaluate import probabilities
from mira.atlas.network import score,batch
from .infer import load_new
from .fusion import np,outputs,apply,rows,ROOT,RESULT,PRIOR,LINEAR,read_params,params,folder,file,save,ensure,digest,predict
from .evaluate import bootstrap
import gc,time


def main():
    setup()
    start=time.monotonic()
    a=file(RESULT)
    run=folder(a["run"])
    data=[r for r in rows() if r[0]=="mer"]
    ensure(len(data)==465,"original rows")
    y=np.array([r[5] for r in data])
    visible=np.array([len(r[7].strip())>20 for r in data])
    ts=[r[7] for r in data]
    result={}
    hit={}
    for name in ("prior","combined"):
        if name=="prior":
            old=old_folder(file(PRIOR)["run"])
            model=restore(old,"cuda")
            v=predict(read_params(old),ts,ts)
            with np.load(old/"fusion.npz",allow_pickle=False) as f:
                weights=dict(f)
        else:
            model=load_new(run)
            v={k:apply(k,params(run,k),ts) for k in LINEAR}
            weights=params(run,"stack")
        neural=[]
        for i,r in enumerate(data):
            neural.append(torch.stack(score(model,batch([r[8]],"cuda"))).cpu().numpy())
            if i%100==0:
                print(name,i,round(time.monotonic()-start,1),flush=True)
        v["clipped"],v["raw"]=np.concatenate(neural,axis=1).astype(float)
        p=probabilities(weights,v)["fusion"] if name=="prior" else outputs(weights,v)["combined"]
        hit[name]=p.argmax(1)==y
        keep=visible&(p.max(1)>=a["cuts"][name])&(v["raw"].max(1)>=a["cuts"]["prior_absolute" if name=="prior" else "absolute"])
        result[name]=dict(correct=int(hit[name].sum()),displayed=int(keep.sum()),correct_displayed=int((keep&hit[name]).sum()),
              per_source=hit[name].reshape(-1,5).sum(0).tolist())
        del model
        gc.collect()
        torch.cuda.empty_cache()
    result["paired"]=bootstrap((hit["combined"].astype(float)-hit["prior"]).reshape(-1,5).mean(1))
    print(result)
    dst=ROOT/"reports/diverse-single.json"
    if dst.exists():
        ensure(file(dst)==result,"single drift")
    else:
        save(dst,result)


if __name__=="__main__":
    main()
