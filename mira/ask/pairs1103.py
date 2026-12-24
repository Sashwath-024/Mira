"""Study 1103: how well number lists split near-twin versions, in settings seen and hidden. python -m mira.ask.pairs1103 pool1100.npz"""
import os;os.environ["OPENBLAS_NUM_THREADS"]="1"
import numpy as np,itertools,sys
from concurrent.futures import ProcessPoolExecutor
D=np.load(sys.argv[1]);D={k:D[k] for k in D}
X=D['X'];M=D['model'].astype(str);R=D['route'].astype(str);E=D['effort'].astype(str);S=np.array([a+'|'+b for a,b in zip(R,E)])
def fit(x,y,s,lam=.3):
    # shrunken two-class LDA
    mu=[x[y==c].mean(0) for c in(0,1)];sd=x.std(0)+1e-6;Z=x/sd;m=[Z[y==c].mean(0) for c in(0,1)]
    r=np.concatenate([Z[y==c]-m[c] for c in(0,1)]);U,s_,V=np.linalg.svd(r,full_matrices=False);v=s_**2/len(r);t=v.sum()/Z.shape[1]
    d=m[1]-m[0];p=V@d;w=(p/((1-lam)*v+lam*t)-p/(lam*t))@V+d/(lam*t);return w/sd,-(w@(m[0]+m[1])/2)
def acc(sc,y,g,k,rng,n=400):
    ok=[]
    for c in(0,1):
        i=np.flatnonzero(y==c)
        if len(i)<k:return np.nan
        ok.append(np.mean([(sc[rng.choice(i,k,replace=False)].mean()>0)==c for _ in range(n)]))
    return np.mean(ok)
def job(p):
    a,b=p;rng=np.random.default_rng(1);i=np.flatnonzero(((M==a)|(M==b))&(D['source']!='app'));x=X[i];y=(M[i]==b).astype(int);s=S[i];out={}
    f=rng.integers(0,4,len(i));sc=np.zeros(len(i))
    for j in range(4):w,c=fit(x[f!=j],y[f!=j],s[f!=j]);sc[f==j]=x[f==j]@w+c
    out['seen']=[round(float(acc(sc,y,s,k,rng)),2) for k in(1,3,8)]
    both=[t for t in sorted(set(s)) if min((y[s==t]==0).sum(),(y[s==t]==1).sum())>=9];res=[]
    for t in both:
        tr=s!=t
        if min((y[tr]==0).sum(),(y[tr]==1).sum())<20:continue
        w,c=fit(x[tr],y[tr],s[tr]);q=x[~tr]@w+c;res.append([t]+[acc(q,y[~tr],None,k,rng) for k in(1,3,8)])
    out['new setting']=[round(float(np.nanmean([r[j] for r in res])),2) for j in(1,2,3)] if res else None;out['by']=[(r[0],[round(float(z),2) for z in r[1:]]) for r in res];return p,out
P=[]
for fam in(['gpt-6.2-sol','gpt-6.2-astra','gpt-6.3-astra'],['gemini-4-argon','gemini-4-carbon','gemini-4-neon','gemini-helium'],['claude-opus-5.5','claude-opus-5.6','claude-fable-5.1','claude-fable-5.2'],['kimi-k3','kimi-k3.1-pro','kimi-k3-swe'],['deepseek-v4.1-flash','deepseek-v4.1-flash-1017','deepseek-v4.1-flash-1214'],):P+=list(itertools.combinations(fam,2))
if __name__=="__main__":
    print(sorted({m for m in M if m.startswith('gpt-6')}))
    with ProcessPoolExecutor(4) as p:
        for (a,b),o in p.map(job,P):print(a,b,'| seen',o['seen'],'| new',o['new setting']);[print('      ',*r) for r in o['by']]
