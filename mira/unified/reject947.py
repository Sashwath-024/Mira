"""Cross-fit an older-version screen while preserving a frozen neural identity."""
from . import evaluate944 as ev, pi945 as pi, fingerprint944 as net, intake944 as src
from .fingerprint944 import np, ROOT, ex, file, ensure, save, staging, digest, LogisticRegression, softmax, threadpool_limits
from sklearn.metrics import roc_auc_score

REPORT=ROOT/"reports/reject947.json"
ART=ex.RUN/"reject947.npz"

def partition(ids,held):
    pool=ids[:,1]!=held
    reserved=np.array([int(key[:2],16)%4==0 for key in ids[:,2]])
    train=pool&~reserved
    cal=pool&reserved&ev.known(ids)
    ensure(cal.any() and len(set(ev.known(ids[train])))==2,"support")
    return train,cal

def static(x,p,base=None):
    logits,_,cos=net.predict(x,p)
    conf=net.confidence(logits,cos)
    out={k:conf[k] for k in ("neural","centroid")}
    if base is not None:out["original"]=softmax(base,axis=1).max(1)
    return logits["neural"].argmax(1),out

def fit(x,ids,ref,held=""):
    train,cal=partition(ids,held)
    clf=LogisticRegression(alpha=1.,class_weight="balanced",max_iter=500)
    clf.fit(x[train],ev.known(ids[train]))
    ensure(max(clf.n_iter_)<500,"convergence")
    scores=dict(ref,screen=clf.decision_function(x))
    cuts={k:float(np.quantile(z[cal],.25)) for k,z in scores.items()}
    return clf,cuts,set(ids[train,4]),dict(train=int(train.sum()),positive=int(ev.known(ids[train]).sum()),
                                            calibration=int(cal.sum()),cuts=cuts)

def measure(ids,pred,values,unseen):
    y=ev.targets(ids)
    known=y>=0
    valid=ids[:,5]!=""
    hit=(y==pred)&valid
    def counts(keep):
        keep=keep&valid
        return dict(kept=int((keep&known).sum()),hits=int((hit&keep).sum()),
                    false_accepts=int((keep&~known).sum()),novel_accepts=int((keep&~known&unseen).sum()))
    out=dict(known=int(known.sum()),valid_known=int((valid&known).sum()),correct=int(hit.sum()),
        valid_outside=int((~known&valid).sum()),novel=int((~known&unseen&valid).sum()))
    for k,(z,keep) in values.items():
        o=out[k]=counts(keep)
        if len(set(known[valid]))==2:o["auc"]=float(roc_auc_score(known[valid],z[valid]))
        if (valid&known).any():o["matched"]=counts(z>=np.quantile(z[valid&known],.25))
    return out

def main():
    regions,_,_=ev.data()
    skip={r[5] for ids,x in regions.values() for r in ids}
    with np.load(src.BANK,allow_pickle=False) as a:skip.update(a["ids"][:,5])
    ensure(digest(pi.ART)==file(pi.INDEX)["sha"] and digest(net.ART)==file(net.META)["sha"],"pins")
    with np.load(net.ART,allow_pickle=False) as a:p=dict(a)
    with np.load(pi.ART,allow_pickle=False) as a:
        keep=~np.isin(a["ids"][:,5],list(skip))
        ids,x,base=a["ids"][keep],a["x"][keep],a["base"][keep]
    ensure(len(ids)==1635,"cohort")
    pred,ref=static(x,p,base)
    sx=net.scale(x,p)
    unseen=np.zeros(len(ids),bool)
    values={k:(np.zeros(len(ids)),np.zeros(len(ids),bool)) for k in [*ref,"screen"]}
    out={"folds":{}}
    for project in sorted(set(ids[:,1].tolist())):
        ix=ids[:,1]==project
        clf,cuts,labels,info=fit(sx,ids,ref,project)
        unseen[ix]=~np.isin(ids[ix,4],list(labels))
        for k,z in dict(ref,screen=clf.decision_function(sx)).items():
            values[k][0][ix]=z[ix]
            values[k][1][ix]=z[ix]>=cuts[k]
        info["results"]=measure(ids[ix],pred[ix],{k:(z[ix],b[ix]) for k,(z,b) in values.items()},unseen[ix])
        out["folds"][project]=info
    out["cross"]=measure(ids,pred,values,unseen)
    clf,cuts,labels,out["fit"]=fit(sx,ids,ref)
    if not ART.exists():
        with staging(ART) as tmp:
            with tmp.open("wb") as f:np.savez(f,w=clf.coef_[0],b=clf.intercept_[0])
    with np.load(ART,allow_pickle=False) as a:
        np.testing.assert_allclose(a["w"],clf.coef_[0])
        np.testing.assert_allclose(a["b"],clf.intercept_[0])
    out["sha"]=digest(ART)
    for k in ("external","benchmark"):
        if k=="external":
            rows,tx=[np.concatenate(pair) for pair in zip(regions["held"],regions["outside"])]
            ix=np.array([not owner.startswith("thomasmustier/") for owner in rows[:,1]])
            rows,tx=rows[ix],tx[ix]
            base=None
        else:
            rows,tx=regions[k]
            with np.load(ev.bench.ART,allow_pickle=False) as a:base=a["base"]
        prediction,s=static(tx,p,base)
        s["screen"]=clf.decision_function(net.scale(tx,p))
        out[k]=measure(rows,prediction,{m:(z,z>=cuts[m]) for m,z in s.items()},
                       ~np.isin(rows[:,4],list(labels)))
    for k in ("cross","external","benchmark"):print(k,out[k])
    if REPORT.exists():ensure(file(REPORT)==out,"replay")
    else:save(REPORT,out)

if __name__=="__main__":
    net.torch.set_num_threads(1)
    with threadpool_limits(1):src.work.guarded(main)
