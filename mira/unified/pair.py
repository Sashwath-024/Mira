"""Developer-session transfer. Train only on external labeled releases."""
from . import work,visible
from .transfer import np,ex,panels,ROOT,ensure,file,save,h,Counter,threadpool_limits,LogisticRegression,TARGETS,digest
from .survey import hf
from scipy.special import expit,softmax,xlogy
from sklearn.metrics import roc_auc_score
from .rise import staging,direct
from concurrent.futures import ThreadPoolExecutor
import json,re
SOURCE="armand0e/claude-fable-5-claude-code"
REV="7388ef96f3179f23b6b3618b96572f1aa9b84510"
LABELS=("claude-fable-5","claude-opus-5-5")
PAIR=[TARGETS.index(m) for m in LABELS]
REPORT=ROOT/"reports/pair936.json"
ART=ex.RUN/"pair936.npz"

def sources():
    active=file(ROOT/"reports/work935.json")["projects"]
    items=[r for r in work.select() if r[0] in active]
    ensure([r[:5] for r in items]==[r for r in file(work.INDEX) if r[0] in active],"source")
    t=hf("/"+SOURCE+"/tree/"+REV+"?recursive=true")
    extra=[[SOURCE,REV,"mit",a["size"],a.get("lfs",a)["oid"],a["path"]] for a in t if a["path"].endswith(".jsonl")]
    ensure(len(extra)==63 and sum(r[3] for r in extra)<76000000,"new")
    return extra+items

def intake(records,train):
    seen={ex.token(r[3]) for r in records}|{ex.token(r.text) for a in train.values() for r in a}
    items=sources()
    ts=[]
    y=[]
    files=set()
    counts=Counter()
    with ThreadPoolExecutor(4) as pool:
        for i,(audit,a) in enumerate(pool.map(work.download,items)):
            k,v,lic,n,key,p=items[i]
            for kind,name,s in a:
                label=int(k!=SOURCE)
                if kind=="unspecified" or name!=LABELS[label]:continue
                tok=ex.token(s)
                if tok in seen:counts["excluded"]+=1;continue
                seen.add(tok)
                ts.append(s)
                y.append(label)
                files.add((label,key))
                counts[name]+=1
            if i%40==0:print(i,len(ts),flush=True)
    return ts,np.array(y),dict(counts=counts,files=[sum(i==j for i,k in files) for j in range(2)],
          source=SOURCE,revision=REV,grid=h(json.dumps([r[:5] for r in items])),projection=h(json.dumps([ts,y])))

def fit(ts,y,test,art=ART,weights=None):
    artifacts={}
    logits=[]
    for k in ("word","char"):
        vec=ex.features(k)
        x=vec.fit_transform(ts)
        clf=LogisticRegression(alpha=.2,max_iter=400,class_weight="balanced" if weights is None else None).fit(x,y,sample_weight=weights)
        ensure(max(clf.n_iter_)<400,"fit")
        artifacts[k+"vocab"]=np.frombuffer(json.dumps(vec.get_feature_names_out().tolist()).encode(),dtype=np.uint8)
        artifacts[k+"idf"]=vec.idf_
        artifacts[k+"coef"]=clf.coef_[0]
        artifacts[k+"bias"]=clf.intercept_[0]
        logits.append(clf.decision_function(vec.transform(test)))
    if not art.exists():
        with staging(art) as path:
            with path.open("wb") as f:np.savez_compressed(f,**artifacts)
    with np.load(direct(art),allow_pickle=False) as a:
        for k,v in artifacts.items():np.testing.assert_allclose(a[k],v)
    return np.mean(logits,axis=0)

def adapt(p,logit):
    mass=p[:,PAIR].sum(1)
    q=expit(logit)
    within=p.copy()
    within[:,PAIR]=.5*(p[:,PAIR]+mass[:,None]*np.column_stack([1-q,q]))
    control=p.copy()
    control[:,PAIR]=np.column_stack([mass,np.zeros(len(p))])
    z=np.log(np.maximum(p,1e-30))
    z[:,PAIR]+=np.column_stack([-logit,logit])/2
    return dict(original=p,all_pair_fable=control,within=within,likelihood=softmax(z,axis=1))

def measure(z,y,keys,base):
    known=y>=0
    hit=z.argmax(1)==y
    result=visible.scores(z,y,keys)
    result["by"]={TARGETS[j]:[int((y==j).sum()),int(hit[y==j].sum())] for j in np.unique(y[known])}
    for name,v in (("entropy",xlogy(z,z).sum(1)),("fixed",base.max(1))):
        take=v>=np.sort(v[known])[-int(.6*known.sum())]
        result[name]=dict(auc=float(roc_auc_score(known,v)),retained=int((take&known).sum()),
             hits=int((hit&take).sum()),false_accepts=int((take&~known).sum()))
    return result

def main():
    train,_,_,_=panels()
    records,old,receipt=visible.sample(train)
    prior=file(visible.REPORT)
    ensure(all(prior[k]==v for k,v in receipt.items()),"input")
    names=[r[2] for r in records]
    ensure(Counter(names)==prior["labels"],"labels")
    test=[r[3] for r in records]
    y=np.array([TARGETS.index(m) if m in TARGETS else -1 for m in names])
    keys=np.array([r[1] for r in records])
    fresh=np.array([k not in old for k in keys])
    base=softmax(ex.Unified().scores(test)["mean"],axis=1)
    for k,i in (("total",y>=-1),("other_sessions",fresh)):
        ensure(visible.scores(base[i],y[i],keys[i])==prior[k]["frozen"],"baseline")
    ts,labels,result=intake(records,train)
    print(result["counts"],flush=True)
    methods=adapt(base,fit(ts,labels,test))
    result["art"]=digest(ART)
    for name,i in (("total",y>=-1),("other_sessions",fresh)):
        known=i&(y>=0)
        can=base[:,PAIR].sum(1)>np.delete(base,PAIR,axis=1).max(1)
        r=result[name]={k:measure(z[i],y[i],keys[i],base[i]) for k,z in methods.items()}
        r.update(pair_can_win=int((known&can).sum()),constant_fable=int((known&(y==PAIR[0])).sum()))
        print(name,[(k,r[k]["correct"],r[k]["false_accepts"]) for k in methods],r["constant_fable"])
    if REPORT.exists():ensure(file(REPORT)==result,"replay")
    else:save(REPORT,result)
if __name__=="__main__":
    with threadpool_limits(1):work.guarded(main)
