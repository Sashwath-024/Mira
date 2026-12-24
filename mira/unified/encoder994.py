"""One more epoch for the 993 encoder with ordinary chats and company weights of its own. See research/study994.md."""
import sys
from collections import Counter
import numpy as np
from . import encoder963 as en,encoder991 as e1,encoder993 as e3,collect994 as c4
from .train962 import K,target
from .collect969 import company
CKPT=en.ENC/"tuned994.pt";STATE=c4.OUT/"state994.pt"

def chats():
    """Training chats as text, version (-1 if undated), source, release."""
    ids,_,ts,m=c4.bank();return [(t,-1 if "undated" in i[4] else target(i[4]),"chat/"+i[3],str(i[4])) for i,t,k in zip(ids.tolist(),ts,m) if k]

def data():
    """The 991 rows and the chats. Version weights are rebuilt by the 965 rule inside e5.training."""
    from . import encoder965 as e5
    keep=e5.training;e5.training=lambda k,more:keep(k,[*more,*chats()])
    try:return e1.training()
    finally:e5.training=keep

def company_weights(rows,c):
    """Every company the same total, then sources and versions, as in study 992."""
    key=[(int(k),s,int(y),g) for k,(_,y,s,g) in zip(c,rows)];n=Counter(k for k in key if k[0]>=0);share={k:min(1.,(v/40)**.5) for k,v in n.items()};tot=Counter()
    for k,v in share.items():tot[k[0]]+=v
    v=np.array([share[k]/(tot[k[0]]*n[k]) if k[0]>=0 else 0. for k in key]);w=(v/v[v>0].mean()).clip(0,6);print("company weight",{int(k):round(float(w[c==k].sum()/w.sum()),3) for k in range(7)},"chat share",{int(k):round(float(sum(a for a,b,r in zip(w,c,rows) if b==k and r[2].startswith("chat/"))/max(w[c==k].sum(),1e-9)),3) for k in range(7)},flush=True);return w
if __name__=="__main__":e3.train(epochs=1,limit=60 if "--try" in sys.argv else None,data=data,start_from=e3.CKPT,ckpt=CKPT,state=STATE,company_weights=company_weights)
