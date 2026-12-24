"""Study 987, exploratory: two-company answers and several replies together."""
import sys
from .perco987 import *
D=np.load(sys.argv[1]);y=D["y"];part=D["part"];mo=D["model"];ch=(part=="choose")&(y!="other")
Z=D["A"]/D["A"][ch].std();P=LogisticRegression(C=.1,class_weight="balanced",max_iter=1000).fit(Z[ch],y[ch]).predict_log_proba(Z)
r=np.random.default_rng(0);N=np.array(NAMES)
for p in("test","new"):
    for n in(1,3,5,10):
        a1=[];a2=[]
        for c in NAMES:
            h1=[];h2=[]
            for m in np.unique(mo[(part==p)&(y==c)]):
                i=np.flatnonzero((part==p)&(mo==m)&(y==c))
                for _ in range(200):
                    o=N[np.argsort(-P[r.choice(i,n,False)].mean(0))];h1.append(o[0]==c);h2.append(c in o[:2])
            if h1:a1.append(np.mean(h1));a2.append(np.mean(h2))
        print(p,n,"replies: company",round(np.mean(a1),3),"in top two",round(np.mean(a2),3),np.round(a1,2))
