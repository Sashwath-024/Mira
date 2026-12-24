"""Version and company networks of 993 refitted with ordinary chats. See research/study994.md."""
import numpy as np
from . import train962 as t,net990 as n0,net993 as n3,collect994 as c4
from .plain993 import features,plain
from .train962 import target
from .collect969 import company
ART=t.ex.RUN/"model994.npz";COMPANY=c4.OUT/"company994.npz"

def rows():
    """Each training chat as it is and, where it has marks, once more without them."""
    ids,x,ts,m=c4.bank();ids,x,ts=ids[m],x[m],[a for a,k in zip(ts,m) if k];q=[plain(a) for a in ts];b=np.array([a!=c and len(c)>40 for a,c in zip(ts,q)])
    p=features("chat-training",[a for a,k in zip(q,b) if k]);return np.vstack((x,p)),np.r_[ids[:,4],ids[b,4]],np.r_[np.array(["chat/"+a for a in ids[:,3]]),np.array(["plain/chat/"+a for a in ids[b,3]])]

def version():
    x,rel,s=rows();run=t.main;known=np.array(["undated" not in a for a in rel])
    def main():
        old=t.extra
        def extra():
            out,parts=old();return out+[(n,np.array([target(a) for a in rel[m]]),x[m]) for n in sorted(set(s)) for m in [(s==n)&known] if m.any()],parts
        t.extra=extra;t.ART=ART;run()
    t.main=main;n3.version()

class Data(n3.Data):
    def __init__(s):
        super().__init__();x,rel,src=rows();s.X=t.torch.cat((s.X.cpu(),t.torch.from_numpy(x))).to(t.DEV);s.rel=np.r_[s.rel,rel];s.src=np.r_[s.src,src];s.y=np.r_[s.y,[company(a) for a in rel]]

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
