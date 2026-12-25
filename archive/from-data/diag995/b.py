import sys;sys.path[:0]=["data/atlas-gpu","."]
import numpy as np
from collections import Counter,defaultdict
from mira.unified import score992 as s2,collect994 as c4,collect992 as c2,encoder991 as e1
from mira.unified.collect969 import company
from mira.unified.score991 import NAME
def st(ts):
    f=lambda g:round(float(np.mean([g(t) for t in ts])),2)
    return f"n={len(ts):5d} curly'={f(lambda t:'’' in t)} straight'={f(lambda t:chr(39) in t)} curly\"={f(lambda t:'“' in t)} straight\"={f(lambda t:chr(34) in t)} emdash={f(lambda t:'—' in t)} endash={f(lambda t:'–' in t)} nbsp={f(lambda t:chr(160) in t or chr(8239) in t)} arrow={f(lambda t:'→' in t)}"
R,_,c=e1.training();S=defaultdict(list)
for r,k in zip(R,c):S[r[2] if not r[2].startswith("ntl") else "ntl",int(k)].append(r[0])
for k in sorted(S):
    if len(S[k])>=40 and k[1]>=0:print("TRAIN",k[0],NAME[k[1]],st(S[k]))
V=defaultdict(list)
from mira.unified.train962 import K,ro
for r in R:
    if r[2]=="speech" and 0<=r[1]<K:V[ro.KNOWN[r[1]]].append(r[0])
for k in V:print("SPEECH",k,st(V[k]))
i,x,t=c2.read("app")
for a in sorted(set(i[:,4])):print("APP",a,st([b for b,k in zip(t,i[:,4]) if k==a]))
ids,x,ts,m=c4.bank()
for a in sorted(set(ids[:,3])):print("CHAT",a,st([b for b,k in zip(ts,ids[:,3]) if k==a]))
