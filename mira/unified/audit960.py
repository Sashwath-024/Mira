"""Reproduce aggregate outcomes and separate family versus version and gate errors."""
from .score960 import *
from .model960 import sp

def main():
    meta=file(REPORT)
    old,base=reference()
    model=r.load(ART,REPORT)
    gate=ex.RUN/"screen954.npz"
    ensure(digest(gate)==file(ROOT/"reports/conditional954.json")["screen_sha"],"gate")
    with np.load(gate,allow_pickle=False) as f:g=dict(f)
    cal=meta["calibration"]
    out={}
    for key,source in (("speech",sp),("project",q.p),("sol",sol958),("supplement",q),("strict",q.prior)):
        data=r.load(source.ART,source.REPORT)
        ids,x=split(data,"test") if key=="speech" else (data["ids"],data["x"])
        z=net.predict(x,base)[0]["neural"]
        x=net.scale(x,old)
        fused=z.copy()
        for b,factor in zip(evidence(x,model),cal["factors"]):
            fused[:,model["classes"]]+=b*(factor/2)
        y=ev.targets(ids)
        gscore=scores(x,model,g)
        masks=[gscore[:,0]>=g["cut"],(gscore/cal["sd"]).sum(1)>=cal["cut"]]
        results=out[key]={}
        for m in sorted(set(ids[:,4])):
            ix=ids[:,4]==m
            row=results[str(m)]=dict(total=int(ix.sum()),kept=[int(t[ix].sum()) for t in masks])
            if not (y[ix]>=0).all():continue
            for k,v in (("baseline",z),("fusion",fused)):
                correct=(v.argmax(1)==y)&ix
                fam=(softmax(v[ix],axis=1)@np.eye(3)[net.GROUP]).argmax(1)
                row[k]=dict(correct=int(correct.sum()),family=int((fam==net.GROUP[y[ix]]).sum()),
                    retained=[int((correct&t).sum()) for t in masks])
                ensure(row[k]["correct"]==meta[key][k]["by"][m],"replay")
        if key=="speech":
            ensure(len(set(zip(ids[:,2],ids[:,4])))==len(ids),"repeat")
            blocks=[set(ids[ids[:,4]==m,2]) for m in net.TARGETS]
            pairs=[len(a&b) for i,a in enumerate(blocks) for b in blocks[:i]]
            out["pair_range"]=[min(pairs),max(pairs)]
    ag.record(ROOT/"reports/audit960.json",out)
if __name__=="__main__":
    torch.set_num_threads(1)
    with threadpool_limits(1):main()
