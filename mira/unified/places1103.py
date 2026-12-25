"""How far ordinary text carries: exact version among siblings and company, one to many replies, same place and new place."""
import os;os.environ["OPENBLAS_NUM_THREADS"]="1"
import re,sys,zlib
import numpy as np
from collections import Counter,defaultdict
from sklearn.linear_model import LogisticRegression
A=sys.argv[1:4]  # BullshitBench, DeseretBench, Econ Beliefs
from mira.unified.perco987 import bench,deseret
from mira.unified.places988 import econ
def nm(m):
    m=re.sub(r'^.*/','',m.lower());m=re.sub(r'[@:].*$','',m);m=re.sub(r'(\d)-(\d)(?!\d)',r'\1.\2',m);return re.sub(r'[-_](low|medium|high|xhigh|max|none|minimal|thinking|reasoning|preview|default|latest)$','',m)
B=[(*r[:3],nm(r[3]),r[4]) for r in bench(A[0])];D=[(*r[:3],nm(r[3]),r[4]) for r in deseret(A[1])];E=[(*r[:3],nm(r[3]),r[4]) for r in econ(A[2])]
from mira.unified.lean989 import STRAIGHT,Reader
import zlib
def view(rows,ms):return [r for r in rows if r[3] in ms]
def group(P,y,k,rng,n=60):
    """share right when k random replies of one version are averaged"""
    out={}
    for c in sorted(set(y)):
        i=np.flatnonzero(y==c)
        if len(i)>=k:out[c]=float(np.mean([P[rng.choice(i,k,replace=False)].mean(0).argmax()==c for _ in range(n)])) if k>1 else float((P[i].argmax(1)==c).mean())
    return round(float(np.mean(list(out.values()))),3)
def run(tag,tr,tests,ms):
    ms=sorted(ms);R=Reader([STRAIGHT(r[4]) for r in tr]);y=np.array([ms.index(r[3]) for r in tr]);n=Counter(y.tolist());w=np.array([len(y)/len(ms)/n[a] for a in y]);m=R.fit(y,w);rng=np.random.default_rng(0)
    for k,t in tests.items():
        P=np.log(m.predict_proba(R.see([STRAIGHT(r[4]) for r in t]))+1e-9);yt=np.array([ms.index(r[3]) for r in t])
        print(tag,'->',k,f'{len(ms)} versions, chance {1/len(ms):.2f}',{q:group(P,yt,q,rng) for q in(1,5,20,60)},flush=True)
btr=[r for r in B if r[0]!='test'];bte=[r for r in B if r[0]=='test']
half=lambda r,h:zlib.crc32(('h'+r[1]).encode())%2==h
for name,O,oname in(('deseret',D,'deseret'),('econ',E,'econ')):
    for co in('claude','gemini','gpt'):
        cb={r[3] for r in B if r[2]==co};ms=cb&{r[3] for r in O if r[2]==co}
        if len(ms)<3:continue
        o=view(O,ms);run(f'{co} | bench',view(btr,ms),{'bench, new questions':view(bte,ms),oname:o},ms)
        run(f'{co} | {oname} half',[r for r in o if half(r,0)],{oname+', other half':[r for r in o if half(r,1)]},ms)
