"""Nonnegative, class-symmetric stacking. No held-out labels enter fitting."""
from .data import ROOT,digest,ensure,save,file,rows,REPORT,direct
from .linear import apply,folder,softmax,loss,np,minimize,threadpool_limits
import sys
from mira.atlas.evaluate import RESULT as PRIOR,predict,probabilities,read_params,threshold

RESULT=ROOT/"reports/diverse.json"
LINEAR=("mixed","word","complete","shape")
FUSED=("mixed","word","shape","clipped","raw")


def params(run,name):
    p=run/(name+".npz")
    ensure(digest(p)==file(run/(name+".json"))["sha"],"weights")
    with np.load(p,allow_pickle=False) as f:
        return dict(f)


def neural(run,mode):
    path=run/(mode+".npy")
    meta=file(run/(mode+".json"))
    ensure(meta["data"]==digest(REPORT) and meta["sha"]==digest(path) and meta["mode"]==mode,"scores")
    return np.load(path,allow_pickle=False).astype(float)


def center(x):
    return x-x.mean(1,keepdims=True)


def features(evidence):
    return np.stack([center(evidence[k]) for k in FUSED],axis=2)


def stack(x,y,pub):
    names=np.unique(pub)
    weights=np.array([len(y)/len(names)/np.sum(pub==k) for k in pub])
    scale=np.sqrt(np.average((x*x).mean(1),axis=0,weights=weights))
    ensure((scale>0).all() and set(names)=={"alpaca","maa"},"stack")
    z=x/scale
    mask=np.ones((len(y),5),bool)
    def train(v):
        def objective(w):
            l,g=loss(v@w,y,weights,mask)
            return l+.5*w@w,np.einsum("ij,ijk->k",g,v)+w
        out=minimize(objective,np.ones(v.shape[2]),method="L-BFGS-B",jac=True,bounds=[(0,None)]*v.shape[2])
        ensure(out.success,"fusion optimizer")
        return out.x
    return dict(scale=scale,w=train(z),linear=train(z[:,:,:3]))


def outputs(p,v):
    z=features(v)/p["scale"]
    probs={k:softmax(v[k],axis=1) for k in LINEAR}
    probs.update(neural=softmax(z[:,:,3],axis=1),no_neural=softmax(z[:,:,:3]@p["linear"],axis=1),
                 combined=softmax(z@p["w"],axis=1))
    return probs


def prepare(run):
    data=[r for r in rows() if r[0]!="train"]
    ts=[r[7] for r in data]
    s,pub,y=[np.array([r[i] for r in data]) for i in (0,1,5)]
    # Prior lab fusion uses no short character channel.
    a=file(PRIOR)
    old=direct(ROOT/"runs"/a["run"])
    ensure(digest(old/"fusion.npz")==a["hashes"]["fusion.npz"],"prior")
    v=predict(read_params(old),ts,ts)
    v["clipped"],v["raw"]=neural(run,"prior")
    with np.load(old/"fusion.npz",allow_pickle=False) as f:
        parent=dict(f)
    mer=s=="mer"
    original_prior=probabilities(parent,v)["fusion"][mer]
    v["clipped"][mer],v["raw"][mer]=neural(run,"mer-prior")
    before=probabilities(parent,v)["fusion"]
    prior_absolute=v["raw"].max(1)
    v={k:apply(k,params(run,k),ts) for k in LINEAR}
    v["clipped"],v["raw"]=neural(run,"updated")
    ids=s=="dev"
    p=stack(features(v)[ids],y[ids],pub[ids])
    original_new=outputs(p,v)["combined"][mer]
    v["clipped"][mer],v["raw"][mer]=neural(run,"mer-updated")
    probs=outputs(p,v)
    sorted_path=run/"mer-sorted.npz"
    if not sorted_path.exists():
        np.savez_compressed(sorted_path,prior=original_prior,combined=original_new)
    else:
        with np.load(sorted_path,allow_pickle=False) as f:
            np.testing.assert_array_equal(f["prior"],original_prior)
            np.testing.assert_array_equal(f["combined"],original_new)
    cal=s=="cal"
    cuts={k:threshold(z[cal].max(1)) for k,z in probs.items()}
    cuts["absolute"]=threshold(v["raw"][cal].max(1))
    cuts["prior"]=a["cuts"]["fusion"]
    cuts["prior_absolute"]=a["absolute"]
    probs["prior"]=before
    dst=run/"stack.npz"
    if not dst.exists():
        np.savez_compressed(dst,**p)
        save(run/"stack.json",dict(sha=digest(dst),cuts=cuts))
    ensure(file(run/"stack.json")["cuts"]==cuts,"threshold drift")
    for k,z in outputs(params(run,"stack"),v).items():
        np.testing.assert_array_equal(z,probs[k])
    archive=run/"decisions.npz"
    bundle=dict(**probs,absolute=v["raw"].max(1),prior_absolute=prior_absolute)
    if archive.exists():
        with np.load(archive,allow_pickle=False) as f:
            for k,z in bundle.items():
                np.testing.assert_array_equal(z,f[k])
    else:
        np.savez_compressed(archive,**bundle)
        save(run/"decisions.json",dict(sha=digest(archive),data=digest(REPORT)))
    print("fusion coefficients",p["w"],flush=True)


if __name__=="__main__":
    with threadpool_limits(limits=1):
        prepare(folder(sys.argv[1]))
