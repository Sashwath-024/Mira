"""Study 987 control: is the gain from the new models or from refitting on fresh questions?"""
import sys
from .perco987 import *
f=sys.argv[1];D=np.load(f);y=D["y"];part=D["part"];q=D["q"];ch=(part=="choose")&(y!="other")
def mix(ks):
    Z=np.hstack([D[k]/D[k][ch].std() for k in ks]);return LogisticRegression(C=.1,class_weight="balanced",max_iter=1000).fit(Z[ch],y[ch]).decision_function(Z)
S={"A raw":D["A"],"A refit":mix("A"),"A+B":mix("AB"),"A+C":mix("AC"),"B+C":mix("BC"),"A+B+C":mix("ABC")}
for n,s in S.items():print(n,*[(p,round(recall(s,y,part==p)[0],3)) for p in("choose","test","new")],{k:round(v,2) for k,v in recall(s,y,part=="new")[1].items()})
P={n:np.array(NAMES)[s.argmax(1)]==y for n,s in S.items()}
for p in("test","new"):
    u=part==p;Q=np.unique(q[u]);C=[c for c in NAMES if (u&(y==c)).any()]
    def tab(h):return np.array([[h[u&(q==k)&(y==c)].sum() for c in C] for k in Q]),np.array([[(u&(q==k)&(y==c)).sum() for c in C] for k in Q])
    r=np.random.default_rng(1);I=r.integers(0,len(Q),(2000,len(Q)));f=lambda h:(lambda a,b:(a[I].sum(1)/b[I].sum(1)).mean(1))(*tab(h))
    for a in("A raw","A refit"):print(p,"A+B+C minus",a,np.quantile(f(P["A+B+C"])-f(P[a]),[.025,.5,.975]).round(3))
