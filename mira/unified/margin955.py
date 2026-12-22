"""Fixed runner-up uncertainty adjustment with calibration-only thresholds."""
from .screen954 import r,net,ev,np,ROOT,file,threadpool_limits,ensure,ag,matched

def main():
    parts=r.inputs()
    old=r.load(net.ART,net.META)
    base=r.load(r.ART,r.REPORT)
    cut=file(r.REPORT)["cuts"]["mixed"]
    def scores(x):
        z=net.predict(x,base)[0]["neural"]
        a=np.sort(z,axis=1)
        return z.argmax(1),np.column_stack([net.scale(x,old)@base["gate_w"]+base["gate_b"],a[:,-1]-a[:,-2]])
    ids,x=parts["developer"]
    rows,t=parts["team_cal"]
    cal=[scores(b)[1] for b in (x[r.gate.partition(ids,"")[1]],t[ev.known(rows)])]
    scale=np.vstack(cal).std(0)
    ensure(min(scale)>0,"flat")
    def adjust(z):return (z/scale).sum(1)
    ks=[int((b[:,0]>=cut).sum()) for b in cal]
    ensure(min(ks)>0,"cal")
    limit=min(float(np.sort(adjust(b))[-k]) for b,k in zip(cal,ks))
    out=dict(limit=limit,scale=scale.tolist(),reference=ks,kept=[int((adjust(b)>=limit).sum()) for b in cal])
    for key in ("team_test","external","benchmark","forms"):
        ids,x=parts[key]
        pred,z=scores(x)
        valid=ids[:,5]!=""
        y=ev.targets(ids)
        known=y>=0
        groups=ids[:,7 if key=="team_test" else 2]
        hit=valid&(pred==y)
        outside=valid&~known
        a=valid&(z[:,0]>=cut)
        b=valid&(adjust(z)>=limit)
        def counts(mask):
            return dict(kept=int((known&mask).sum()),correct=int((hit&mask).sum()),
                        accepted=int((outside&mask).sum()),by={str(m):int((mask&(ids[:,4]==m)).sum()) for m in set(ids[outside,4])})
        diff=b.astype(float)-a
        result=out[key]=dict(known=int(known.sum()),outside=int(outside.sum()),original=counts(a),margin=counts(b),
            matched=counts(valid&matched(adjust(z),valid&known,int((a&known).sum()))),
            correct_change95=ev.delta(groups[known],(diff*hit)[known]),false_change95=ev.delta(groups[outside],diff[outside]))
        print(key,[[v["kept"],v["correct"],v["accepted"]] for v in (counts(a),counts(b),result["matched"])])
    ag.record(ROOT/"reports/margin955.json",out)

if __name__=="__main__":
    net.torch.set_num_threads(1)
    with threadpool_limits(1):main()
