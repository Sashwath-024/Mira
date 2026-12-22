"""Pairwise preference learning. Text only at comparison time."""
from collections import Counter,defaultdict
from scipy.stats import rankdata
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score
from .transfer import panels,ex,np,TARGETS,ROOT,save,file,h,json,ensure,threadpool_limits,LogisticRegression,digest
from mira.storage import staging
from .matched import clean,work,HF,get,pi,re

SOURCE="alvarobartt/hf-mem-traces"
REV="0c044ab0f97d609b9a20b6352f0e46f56c302602"
BLOB="104cf165046091207c9f3c54a646e6bb48055ca9"
ART=ex.RUN/"verify942.npz"
REPORT=ROOT/"reports/verification942.json"

def dataset():
    b=get(HF+"datasets/"+SOURCE+"/resolve/"+REV+"/runs/release-e4babc0-20261112/results.jsonl",1118650)
    pi.verify(b,BLOB)
    seen=set()
    prompts=defaultdict(set)
    rows=[]
    for line in b.splitlines():
        r=json.loads(line)
        g,c,m=r["prompt_id"],r["harness"],r["model"].split("/")[-1]
        ensure((g,c,m) not in seen and work.release(r["model"])==m,"client")
        seen.add((g,c,m))
        prompts[g].add(h(" ".join(r["prompt"].split())))
        rows.append(ex.Row(c,g,c,m,clean(r["answer"])))
    ensure(len(rows)==322 and len(prompts)==7 and Counter(r.group for r in rows)==dict.fromkeys(prompts,46),"grid")
    return rows,{g:len(s) for g,s in prompts.items()}

def style(s):
    lines=s.splitlines()
    words=re.findall(r"\b\w+\b",s.lower())
    counts=Counter(words)
    funcs="a an and as at be but by for from i if in is it of on or that the this to was which with you".split()
    p=[len(s),len(words),len(lines),len(counts)/max(1,len(words)),np.mean(list(map(len,lines))) if lines else 0]
    p.extend(1000*s.count(c)/max(1,len(s)) for c in [" ","\n","\n\n",".",",",":","!","?","-","—","*","#","(",chr(96),'"',"/",";","="])
    p.extend(100*counts[w]/max(1,len(words)) for w in funcs)
    p.extend(100*len(re.findall(x,s,re.M))/max(1,len(lines)) for x in [r"^[-*] ",r"^\d+\.",r"^#",r"^ +",r"^$"])
    return np.log1p(p)

def shape(s):
    return re.sub(r"\d+|[A-Za-z]+",lambda m:"0" if m[0].isdigit() else "W" if m[0][0].isupper() else "w",s)

class Features:
    def __init__(self,training):
        self.views=[]
        for k in ("word","char","shape"):
            vec=ex.features("word" if k=="word" else "char")
            if k=="shape":vec.set_params(preprocessor=shape)
            self.views.append(vec.fit(training))
    def encode(self,ts):
        return [v.transform(ts) for v in self.views],np.stack([style(t) for t in ts])
    def sampled(self,enc,i,j):
        views,s=enc
        return np.column_stack([np.asarray(v[i].multiply(v[j]).sum(1)).ravel() for v in views]+[np.abs(s[i]-s[j])])

def pairs(rows,panel):
    rng=np.random.default_rng(942)
    by=defaultdict(list)
    labels=defaultdict(set)
    for i,r in enumerate(rows):
        by[r.source,r.group].append(i)
        labels[panel[i]].add(r.model)
    tokens=[ex.token(r.text) for r in rows]
    groups=defaultdict(list)
    for (task,g),idx in by.items():
        for label in sorted({rows[j].model for j in idx}):groups[task,label].append((g,idx))
    triples=[]
    for i,r in enumerate(rows):
        pool=groups[r.source,r.model]
        for ix in rng.permutation(len(pool)):
            g,idx=pool[ix]
            if g==r.group:continue
            pos=[j for j in idx if rows[j].model==r.model and tokens[i]!=tokens[j]]
            neg=[j for j in idx if rows[j].model!=r.model and tokens[i]!=tokens[j]]
            if not pos or not neg:continue
            j=int(rng.choice(pos))
            neg=[k for k in neg if tokens[k]!=tokens[j]]
            if not neg:continue
            triples.append((i,j,int(rng.choice(neg))))
            if len(triples)>=8 and triples[-8][0]==i:break
    support=Counter((panel[i],rows[i].model) for i,j,k in triples)
    weights=np.array([1/len(labels[panel[i]])/support[panel[i],rows[i].model] for i,j,k in triples])
    return np.array(triples),weights/weights.mean()

def fit(rows,panel,feat,enc):
    triples,weights=pairs(rows,panel)
    diff=[]
    for start in range(0,len(triples),256):
        i,j,k=triples[start:start+256].T
        diff.append(feat.sampled(enc,i,j)-feat.sampled(enc,i,k))
    x=np.vstack(diff)
    x=np.vstack([x,-x])
    scale=StandardScaler(with_mean=False).fit(x).scale_
    y=np.repeat([1,0],len(triples))
    model=LogisticRegression(alpha=1.,fit_intercept=False,max_iter=500).fit(x/scale,y,sample_weight=np.tile(weights,2))
    ensure(max(model.n_iter_)<500,"fit")
    coef=model.coef_[0]/scale
    meta=dict(triples=len(triples),sha=h(json.dumps(rows)),recipe=942)
    if not ART.exists():
        with staging(ART) as tmp:
            with tmp.open("wb") as f:np.savez(f,coef=coef,sha=meta["sha"])
    with np.load(ART,allow_pickle=False) as a:
        ensure(str(a["sha"])==meta["sha"],"gallery")
        np.testing.assert_allclose(a["coef"],coef)
    return coef,meta

def similarity(q,ref,coef):
    qv,qs=q
    rv,rs=ref
    z=np.zeros((len(qs),len(rs)))
    cos=np.zeros_like(z)
    for j,(a,b) in enumerate(zip(qv,rv)):
        dot=(a@b.T).toarray()
        z+=coef[j]*dot
        cos+=dot/len(qv)
    for w,a,b in zip(coef[3:],qs.T,rs.T):
        z+=w*np.abs(a[:,None]-b[None,:])
    return z,cos

def combine(base,sim,cos):
    return dict(original=base,similarity=sim,cosine=cos,
        ensemble=(rankdata(base,axis=1)+rankdata(sim,axis=1))/2)

def support(rows):
    return Counter(r.model for r in rows)

def gallery(mats,rows,panel):
    answer=[]
    for z in mats:
        v=np.zeros((len(z),20))
        for p in sorted(set(panel)):
            js=sorted({TARGETS.index(r.model) for r,g in zip(rows,panel) if g==p})
            scores=np.column_stack([z[:,[i for i,r in enumerate(rows) if panel[i]==p and r.model==TARGETS[j]]].mean(1) for j in js])
            v[:,js]+=scores-scores.mean(1,keepdims=True)
        answer.append(v/len(set(panel)))
    return answer

def stats(test,labels,scores):
    y=np.array([labels.index(r.model) if r.model in labels else -1 for r in test])
    valid=np.array([bool(r.text) for r in test])
    group=np.array([r.group for r in test])
    family=np.array([r.y for r in test])
    known=y>=0
    out=dict(known=int(known.sum()),outsiders=int((~known).sum()),valid=int((valid&known).sum()),
             valid_outside=int((valid&~known).sum()),labels=support(test))
    for name,z in scores.items():
        pred=z.argmax(1)
        hit=(pred==y)&valid
        margin=np.sort(z,axis=1)[:,-1]-np.sort(z,axis=1)[:,-2]
        n=int(.6*(known&valid).sum())
        keep=valid&(margin>=np.sort(margin[known&valid])[-n]) if n else valid&False
        def auc(mask):
            ix=mask&valid
            return float(roc_auc_score(known[ix],margin[ix])) if len(set(known[ix]))==2 else None
        by=sorted(set(group))
        r=out[name]=dict(correct=int(hit.sum()),by={m:int(hit[y==j].sum()) for j,m in enumerate(labels)},
            kept=int((known&keep).sum()),hits=int((keep&hit).sum()),false_accepts=int((keep&~known).sum()),
            auc=auc(valid),family_auc=[auc(family==i) for i in range(3)],prompt_auc=[auc(group==g) for g in by],
            per_prompt=[float(hit[(group==g)&known].mean()) for g in by],
            ties=int(((margin==0)&known&valid).sum()))
        delta=np.array(r["per_prompt"])-np.array(out["original"]["per_prompt"])
        r["delta95"]=np.quantile(np.random.default_rng(942).choice(delta,(5000,len(delta))).mean(1),[.025,.975]).tolist()
    return out

def reference(test,base,sims,cross):
    clients=("codex","claude-code") if cross else ("pi",)
    ix=[i for i,r in enumerate(test) if r.source in clients]
    labels=sorted({test[i].model for i in ix}&set(TARGETS))
    ensure(len(labels)==(9 if cross else 13),"labels")
    prior=base[ix][:,[TARGETS.index(m) for m in labels]]
    vals=[np.zeros_like(prior) for _ in sims]
    grid=[]
    for pos,i in enumerate(ix):
        r=test[i]
        sizes=[]
        for j,label in enumerate(labels):
            bank={}
            for k,a in enumerate(test):
                if a.source!="pi" or a.group==r.group or a.model!=label or not a.text:continue
                key=ex.token(a.text)
                if key!=ex.token(r.text):bank.setdefault(key,k)
            ids=list(bank.values())
            sizes.append(len(ids))
            if ids:
                for z,v in zip(sims,vals):v[pos,j]=z[i,ids].mean()
        grid.append(sizes)
    grid=np.asarray(grid)
    keep=(grid>0).all(1)
    result=dict(reference_counts=Counter(map(int,grid.ravel())),full_grid=int((grid==6).all(1).sum()),
                queries=len(ix),supported=int(keep.sum()))
    for name,subset in [("available",keep),("six",(grid==6).all(1))]:
        if subset.any() and any(test[i].model in labels for i,b in zip(ix,subset) if b):
            result[name]=stats([test[i] for i,b in zip(ix,subset) if b],labels,
                    combine(prior[subset],vals[0][subset],vals[1][subset]))
    return result

def main():
    test,groups=dataset()
    print("prompt variants",groups,flush=True)
    train,_,_,_=panels()
    rows=sum(train.values(),[])
    panel=[g for g,a in train.items() for r in a]
    ts=[r.text for r in rows]
    query=[r.text for r in test]
    overlaps={ex.token(t) for t in ts}&{ex.token(t) for t in query if t}
    ensure(not overlaps,"overlap")
    feat=Features(ts)
    enc=feat.encode(ts)
    coef,meta=fit(rows,panel,feat,enc)
    print(meta["triples"],flush=True)
    q=feat.encode(query)
    base=ex.Unified().scores(query)["mean"]
    sim,cos=gallery(similarity(q,enc,coef),rows,panel)
    both=similarity(q,q,coef)
    result=dict(source=SOURCE,revision=REV,blob=BLOB,groups=groups,fit=meta,
                training={k:support(a) for k,a in train.items()},sha=digest(ART),
                direct=stats(test,list(TARGETS),combine(base,sim,cos)),
                pi=reference(test,base,both,False),cross=reference(test,base,both,True))
    result=json.loads(json.dumps(result))
    for name in ("direct","pi","cross"):
        s=result[name] if name=="direct" else result[name].get("available")
        if s:print(name,s["known"],s["valid"],[s[k]["correct"] for k in ("original","similarity","cosine","ensemble")])
    if REPORT.exists():ensure(file(REPORT)==result,"replay")
    else:save(REPORT,result)

if __name__=="__main__":
    with threadpool_limits(1):work.guarded(main)
