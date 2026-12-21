"""Check same-study deployment preprocessing and Gata contributor uncertainty."""
import numpy as np
from .exact import checked,Unified,canonical,evaluate,ROOT,save
from .chat import prepare,restore,REPORT,load,file,threadpool_limits
from .screen import reload,RESULT,extract,membership

def main():
    m=Unified()
    a=[r for r in checked() if r.source=="prong4"]
    b=[r._replace(text=canonical(r.text)) for r in a]
    score=evaluate(m,b)
    data,_=prepare()
    gata=[r for r in data if r[0]=="gata"]
    old,_=restore()
    p=load(file(REPORT))
    params=reload(file(RESULT))
    d,pred,support,*_=extract(old,p,[r[7] for r in gata])
    keep=membership(d,support,params)>=params["cut"]
    hit=keep&(pred==0)
    groups,idx=np.unique([r[4] for r in gata],return_inverse=True)
    a=np.stack([np.bincount(idx,weights=w) for w in (np.ones(len(idx)),keep,hit)],axis=1)
    samp=a[np.random.default_rng(931).integers(0,len(groups),size=(10000,len(groups)))].sum(axis=1)
    ci=np.quantile(samp[:,2]/samp[:,0],[.025,.975]).tolist()
    out=dict(prong4_canonical=score,gata=dict(users=len(groups),counts=a.sum(axis=0).tolist(),yield_interval=ci))
    save(ROOT/"reports/unified-replay.json",out)
    print(score["mean"]["correct"],out["gata"])
if __name__=="__main__":
    with threadpool_limits(limits=1):main()
