"""Study 1103: one random number per fresh chat. python -m mira.ask.one1103 <llm-random-number-benchmark clone>"""
import sys
import json,collections as C,numpy as np
R=[json.loads(l) for l in open(sys.argv[1]+'/data/results.jsonl')]
R=[r for r in R if r['valid']]
print(C.Counter((r['range'],r['prompt_id']) for r in R))
print(C.Counter((r['model'],r['effort']) for r in R if r['range']==1000 and r['prompt_id']=='main'))
rng=np.random.default_rng(0)
def D(rg,pid):
    d=C.defaultdict(list)
    for r in R:
        if r['range']==rg and r['prompt_id']==pid and r['model']!='python-random':d[r['model'],r['effort']].append(r['number'])
    return d
def lp(xs,rg,a=.3):
    c=np.bincount(xs,minlength=rg+1)[1:]+a/ (rg/50);return np.log(c/c.sum())
for rg in(10,100,1000):
    d=D(rg,'main');ks=sorted(d);models=sorted({m for m,_ in ks})
    tr={};te={}
    for k in ks:
        x=np.array(d[k]);x=rng.permutation(x);tr[k]=x[:len(x)//2];te[k]=x[len(x)//2:]
    for mode in('same setting','other effort'):
        out={}
        for n in(1,3,5,10,20,50):
            ok=t=0;sib=0
            for (m,e) in ks:
                if mode=='same setting':L={q:np.logaddexp.reduce([lp(tr[k],rg) for k in ks if k[0]==q],0)-np.log(sum(k[0]==q for k in ks)) for q in models}
                else:
                    if sum(k[0]==m for k in ks)<2:continue
                    L={q:np.logaddexp.reduce([lp(tr[k],rg) for k in ks if k[0]==q and k!=(m,e)],0)-np.log(sum(k[0]==q and k!=(m,e) for k in ks)) for q in models}
                M=np.stack([L[q] for q in models])
                for _ in range(200):
                    s=rng.choice(te[m,e],n,replace=False) if n<=len(te[m,e]) else rng.choice(te[m,e],n)
                    ok+=models[M[:,s-1].sum(1).argmax()]==m;t+=1
            out[n]=round(ok/t,2)
        print(rg,mode,len(models),'models',out)
print('--- pairs, 1-1000')
d=D(1000,'main')
P={k:D(1000,k) for k in('para1','para2')}
def pair(a,b,n,tr,te):
    L=[np.logaddexp.reduce([lp(x,1000) for x in tr[m]],0) for m in(a,b)];ok=0;N=0
    for c,m in enumerate((a,b)):
        for z in te[m]:
            for _ in range(300):s=rng.choice(z,n,replace=len(z)<n);ok+=(L[1][s-1].sum()>L[0][s-1].sum())==c;N+=1
    return round(ok/N,2)
ms=sorted({m for m,_ in d})
for a,b in(('gpt-6.2-sol','gpt-6.2-astra'),('gpt-6.2-sol','gpt-6.1-terra'),('claude-opus-5-5','claude-fable-5-2'),('claude-opus-5-5','claude-sonnet-5-5')):
    print(a,b,'low+medium -> high',[pair(a,b,n,{m:[d[m,'low'],d[m,'medium']] for m in(a,b)},{m:[d[m,'high']] for m in(a,b)}) for n in(1,3,5,10,20)],
      'new wording',[pair(a,b,n,{m:[d[m,'low'],d[m,'medium'],d[m,'high']] for m in(a,b)},{m:[P[q][m,e] for q in P for e in('low',) if P[q].get((m,e))] for m in(a,b)}) for n in(1,3,5,10,20)] if P['para1'].get((a,'low')) and P['para1'].get((b,'low')) else '')
