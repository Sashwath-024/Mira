"""Version and company networks refitted with plain copies of replies that had formatting marks. See research/study993.md."""
import json
import numpy as np
from . import train962 as t,net990 as n0,net991 as n1,encoder991 as e1
from .plain993 import OUT,features,plain
from .train962 import K,ro
ART=t.ex.RUN/"model993.npz";COMPANY=OUT/"company993.npz"

def rows():
    """Plain text features, version, company, release and source for every training row that plain changes."""
    R,_,c=e1.training();q=[(plain(r[0]),r,int(k)) for r,k in zip(R,c)];q=[a for a in q if a[0]!=a[1][0] and len(a[0])>40]
    return features("training",[a[0] for a in q]),np.array([a[1][1] for a in q]),np.array([a[2] for a in q]),np.array([ro.KNOWN[a[1][1]] if 0<=a[1][1]<K else str(a[1][3]).lower().split("/")[-1] for a in q]),np.array(["roller" if a[1][2]=="roller" else "plain/"+a[1][2] for a in q])

def version():
    """The 991 fit with one more group of sources. main() reads t.extra last, so the 991 additions stay."""
    x,y,_,_,s=rows();run=t.main
    def main():
        old=t.extra
        def extra():
            out,parts=old();return out+[(n,y[(s==n)&(y>=0)],x[(s==n)&(y>=0)]) for n in sorted(set(s)) if ((s==n)&(y>=0)).any()],parts
        t.extra=extra;t.ART=ART;run()
    t.main=main;n1.version()

class Data(n1.Data):
    def __init__(s):
        super().__init__();x,_,c,rel,src=rows();m=c>=0;s.X=t.torch.cat((s.X.cpu(),t.torch.from_numpy(x[m]))).to(t.DEV);s.rel=np.r_[s.rel,rel[m]];s.src=np.r_[s.src,src[m]];s.y=np.r_[s.y,c[m]]

def predict(sets):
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
