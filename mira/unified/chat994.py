"""Step 1 of study 994: company and version by 991, and by 993 with --993, on open single-writer chats."""
import json,sys
from collections import Counter
import numpy as np
from . import score965 as s5,score991 as s1,net991 as n1,collect994 as c4
from .train962 import K,ROOT,target,ro
from .collect969 import company
REPORT=ROOT/"reports/chat994.json"

def main():
    d={"chat "+k:v for k,v in c4.read().items()};P={"991":(n1.predict(d),s1.encoder(d))}
    if "--993" in sys.argv:
        from . import net993 as n3,encoder993 as e3,score993,plain993 as pl
        P["993"]=(n3.predict(d),s1.encoder(d,"993",e3.CKPT,pl.OUT/"encoder-company.npz"))
    out={}
    for t,(N,E) in P.items():
        H,L=s5.logits(d,t)
        for k,(i,_,_) in d.items():
            c=np.array([company(a) for a in i[:,4]]);y=np.array([target(a) for a in i[:,4]]);z=s5.norm(.8*L[k]+.2*H[k])[:,:K].argmax(1);g={"network":N[k][:,:6].argmax(1),"encoder":E[k][:,:6].argmax(1),"average":(N[k]+E[k])[:,:6].argmax(1)}
            out[f"{t} {k}"]=r=dict(replies=len(i),company={a:int((v==c).sum()) for a,v in g.items()},version=int((z==y).sum()) if (y<K).all() else None,called={s1.NAME[a]:n for a,n in Counter(g["average"].tolist()).most_common()},versions={ro.KNOWN[a]:n for a,n in Counter(z.tolist()).most_common(4)});print(t,k,r)
    REPORT.write_text(json.dumps(out,indent=1),encoding="utf-8",newline="\n")
if __name__=="__main__":main()
