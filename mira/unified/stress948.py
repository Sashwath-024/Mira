"""Exclude entire negative versions and negative families as well as projects."""
from . import reject947 as gate
from .reject947 import ev, pi, net, src, np, ROOT, REPORT as PRIOR, digest, ensure, file, save, threadpool_limits
from mira.current.data import family

REPORT=ROOT/"reports/stress948.json"

def stress(ids,x,pred,mode):
    y=ev.targets(ids)
    families=np.array([family(m) for m in ids[:,4]])
    key=ids[:,4] if mode=="version" else families.astype(str)
    results={}
    for k in sorted(set(key[y<0].tolist())):
        excluded=(key==k)&(y<0)
        fam=np.unique(families[excluded])
        ensure(len(fam)==1,"family")
        keep=~excluded
        support=(families==fam[0])&(y>=0)
        known=outside=accepted=hits=errors=0
        for project in sorted(set(ids[:,1].tolist())):
            ix=(ids[:,1]==project)&(excluded|support)
            if not ix.any():continue
            clf,cuts,labels,_=gate.fit(x[keep],ids[keep],{},project)
            ensure(not set(ids[excluded,4])&labels,"leakage")
            answer=clf.decision_function(x[ix])>=cuts["screen"]
            known+=int(support[ix].sum())
            outside+=int(excluded[ix].sum())
            accepted+=int((support[ix]&answer).sum())
            hits+=int(((y[ix]==pred[ix])&answer).sum())
            errors+=int((excluded[ix]&answer).sum())
        results[k]=dict(family=["GPT","Claude","Gemini"][fam[0]],known=known,kept=accepted,hits=hits,
                        outside=outside,false_accepts=errors)
    ensure(sum(r["outside"] for r in results.values())==int((y<0).sum()),"coverage")
    return dict(by=results,macro=float(np.mean([r["false_accepts"]/r["outside"] for r in results.values()])),
                false_accepts=sum(r["false_accepts"] for r in results.values()))

def main():
    ensure(digest(pi.ART)==file(pi.INDEX)["sha"] and digest(net.ART)==file(net.META)["sha"],"pins")
    regions,_,_=ev.data()
    skip={r[5] for ids,x in regions.values() for r in ids}
    with np.load(src.BANK,allow_pickle=False) as a:skip.update(a["ids"][:,5])
    with np.load(pi.ART,allow_pickle=False) as a:
        keep=~np.isin(a["ids"][:,5],list(skip))
        ids,x=a["ids"][keep],a["x"][keep]
    with np.load(net.ART,allow_pickle=False) as a:p=dict(a)
    pred,_=gate.static(x,p)
    ensure(len(ids)==1635 and int((pred==ev.targets(ids)).sum())==file(PRIOR)["cross"]["correct"],"replay")
    sx=net.scale(x,p)
    out={m:stress(ids,sx,pred,m) for m in ("version","family")}
    print(out)
    if REPORT.exists():ensure(file(REPORT)==out,"replay")
    else:save(REPORT,out)

if __name__=="__main__":
    net.torch.set_num_threads(1)
    with threadpool_limits(1):src.work.guarded(main)
