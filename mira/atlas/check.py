"""Post-result diagnostic only. No changes to scorer or thresholds."""
from .gpu import setup,torch
from .network import score,batch
from .evaluate import (ROOT,RESULT,rows,file)
from .evaluate import compare,center,read_params,predict,probabilities,ensure,save,digest,StandardScaler,fit_lr,np,threadpool_limits
from .data import tokenizer,clean,CAP,norm
from .infer import folder,restore
from mira.single.external import VERSIONS,BASE


def main():
    setup()
    a=file(RESULT)
    run=folder(a["run"])
    for k,h in a["hashes"].items():
        ensure(digest(run/k)==h,"assets")
    allrows=rows()
    train={norm(r[5]) for r in allrows if r[0]=="train"}
    data=[r for r in allrows if r[0]!="train"]
    s,d,key,y=[np.array([r[j] for r in data]) for j in (0,1,2,4)]
    params=read_params(run)
    v=predict(params,[r[5] for r in data],[r[7] for r in data])
    v["clipped"],v["raw"]=np.load(run/"neural.npy",allow_pickle=False).astype(float)
    with np.load(run/"fusion.npz",allow_pickle=False) as f:
        fuse=dict(f)
    p=probabilities(fuse,v)
    tr=s=="fusion"
    x=np.column_stack([center(v[k]) for k in ("full","shape")])
    z=StandardScaler().fit(x[tr]).transform(x)
    w,b=fit_lr(z[tr],y[tr])
    stripped=z@w.T+b
    valid=np.array([bool(r[6]) for r in data])
    ablation={}
    for name in ("test","domain","version","joint","stress"):
        ids=(s==name)&(y<5)
        ablation[name]=float(((stripped[ids].argmax(1)==y[ids])&valid[ids]).mean())
        ensure(int(((p["fusion"][ids].argmax(1)==y[ids])&valid[ids]).sum())==a["groups"][name]["fusion"]["correct"],"replay")
    ids=s=="domain"
    ablation["change"]=compare(dict(fusion=p["fusion"][ids],full=stripped[ids]),y[ids],d[ids],key[ids],valid[ids])
    print(ablation,flush=True)
    src=BASE/"external.json"
    ensure(digest(src)==file(ROOT/"reports/single-external-source.json")["sha256"],"publisher")
    raw=file(src)
    ensure(raw["versions"]==VERSIONS and len(raw["answers"])==93,"grid")
    texts=[clean(t) for row in raw["answers"] for t in row[1:]]
    tok=tokenizer()
    enc=tok.encode_batch(texts,add_special_tokens=False)
    short=[t[:e.offsets[CAP-1][1]] if len(e.ids)>CAP else t for t,e in zip(texts,enc)]
    v=predict(params,texts,short)
    model=restore(run,"cuda")
    ll=[]
    for i in range(0,len(enc),16):
        ll.append(torch.stack(score(model,batch([e.ids[:CAP] for e in enc[i:i+16]],"cuda"))).cpu().numpy())
    v["clipped"],v["raw"]=np.concatenate(ll,axis=1).astype(float)
    z=probabilities(fuse,v)["fusion"]
    y=np.tile([0,0,1,1,1],93)
    hit=(z.argmax(1)==y)&np.array([bool(e.ids) for e in enc])
    accepted=(z.max(1)>=a["cuts"]["fusion"])&(v["raw"].max(1)>=a["absolute"])&np.array([len(t.strip())>20 for t in texts])
    result=dict(versions=VERSIONS,total=len(y),correct=int(hit.sum()),per_source=hit.reshape(-1,5).sum(0).tolist(),
        family_balanced=float((hit[y==0].mean()+hit[y==1].mean())/2),accepted=int(accepted.sum()),
        right_accepted=int(hit[accepted].sum()),training_overlap=sum(norm(t) in train for t in texts))
    print(result)
    path=ROOT/"reports/atlas-check.json"
    out=dict(no_neural=ablation,external=result)
    if path.exists():
        ensure(file(path)==out,"replay")
    else:
        save(path,out)


if __name__=="__main__":
    with threadpool_limits(limits=1):
        main()
