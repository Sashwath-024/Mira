"""Version and company networks refitted with the open pool and the 990 sources. See research/study991.md."""
import numpy as np
from . import train962 as t,net990 as n0,collect990 as c0,collect991 as c1
from .train962 import K,target
from .collect969 import company
ART=t.ex.RUN/"model991.npz";COMPANY=c1.OUT/"company991.npz"

def version():
    t.CODE=t.AGENTS=t.TRACE=t.BENCH=True;t.MAKERS=False;old=t.extra;t.ART=ART
    def extra():
        out,parts=old()
        for n,(ids,x,_) in c0.read("train").items():m=ids[:,0]!="held";out.append((n,np.array([target(a) for a in ids[m,4]]),x[m].astype(np.float16)))
        ids,x=c1.raw("pool");m=(ids[:,1]=="train")&(ids[:,4]!="qwen3.8-max-undated");out.append(("ntl",np.array([target(a) for a in ids[m,4]]),x[m]));return out,parts
    t.extra=extra;t.main()

class Data(n0.Data):
    """The 990 rows plus the pool as one source."""
    def __init__(s):
        super().__init__();ids,x=c1.raw("pool");m=ids[:,1]=="train";ids,x=ids[m],x[m];s.X=t.torch.cat((s.X.cpu(),t.torch.from_numpy(np.array(x,np.float16)))).to(t.DEV)
        s.rel=np.r_[s.rel,ids[:,4].astype(str)];s.src=np.r_[s.src,np.full(len(ids),"ntl")];s.y=np.r_[s.y,[company(a) for a in ids[:,4]]]

def predict(sets):
    """Company scores. WildClawBench uses networks without Roller, which shares its tasks."""
    old=dict(np.load(COMPANY)) if COMPANY.exists() else {};need=[k for k in sets if k not in old or len(old[k])!=len(sets[k][1])]
    if need:
        D=Data()
        for f in ("roller","none"):
            use=[k for k in need if (k in ("claw","roller"))==(f=="roller")]
            if use:
                s=n0.fit(D,"more",f)
                for k in use:old[k]=s(sets[k][1])
        np.savez(COMPANY,**old)
        # The rows fill most of a 6 GB card, so later readers crawl if they stay there.
        import gc;del D,s;gc.collect();t.torch.cuda.empty_cache()
    return {k:old[k] for k in sets}
if __name__=="__main__":version()
