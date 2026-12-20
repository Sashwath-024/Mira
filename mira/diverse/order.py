"""Batch-composition check for exactly the cases where the two batched rankings differed."""
from mira.atlas.gpu import setup,torch
from mira.atlas.infer import folder as old_folder,restore
from mira.atlas.evaluate import probabilities
from mira.atlas.network import score,batch
from .infer import load_new
from .fusion import np,outputs,apply,rows,ROOT,RESULT,PRIOR,LINEAR,read_params,params,folder,file,save,ensure,digest,predict
import gc


def main():
    setup()
    run=folder(file(RESULT)["run"])
    data=[r for r in rows() if r[0]!="train"]
    mer=np.array([r[0]=="mer" for r in data])
    subset=[r for r in data if r[0]=="mer"]
    y=np.array([r[5] for r in subset])
    result={}
    for name in ("prior","combined"):
        with np.load(run/"decisions.npz",allow_pickle=False) as a:
            official=a[name][mer].argmax(1)
        with np.load(run/"mer-sorted.npz",allow_pickle=False) as a:
            sorted_pred=a[name].argmax(1)
        changed=np.where(official!=sorted_pred)[0]
        out=result[name]=dict(official_correct=int((official==y).sum()),sorted_correct=int((sorted_pred==y).sum()),
                              changed=len(changed),single_official=0,single_sorted=0,single_other=0)
        if len(changed):
            if name=="prior":
                old=old_folder(file(PRIOR)["run"])
                net=restore(old,"cuda")
                features=read_params(old)
                with np.load(old/"fusion.npz",allow_pickle=False) as a:
                    f=dict(a)
            else:
                net=load_new(run)
                features={k:params(run,k) for k in LINEAR}
                f=params(run,"stack")
            for i in changed:
                r=subset[i]
                if name=="prior":
                    v=predict(features,[r[7]],[r[7]])
                else:
                    v={k:apply(k,p,[r[7]]) for k,p in features.items()}
                v["clipped"],v["raw"]=[z.cpu().numpy().astype(float) for z in score(net,batch([r[8]],"cuda"))]
                p=probabilities(f,v)["fusion"] if name=="prior" else outputs(f,v)["combined"]
                pred=int(p[0].argmax())
                key="single_official" if pred==official[i] else "single_sorted" if pred==sorted_pred[i] else "single_other"
                out[key]+=1
            del net
            gc.collect()
            torch.cuda.empty_cache()
    print(result)
    dst=ROOT/"reports/diverse-order.json"
    if dst.exists():
        ensure(file(dst)==result,"order drift")
    else:
        save(dst,result)


if __name__=="__main__":
    main()
