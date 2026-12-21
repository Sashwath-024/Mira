"""Grouped model-setting probes. No output text, vocabulary or weights in reports."""
import platform,subprocess,sys
import numpy as np
import sklearn
from sklearn.neural_network import MLPClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_limits
from .data import FOUR,SIX,ROOT,AUDIT,checked,split,save,file,ensure,digest
from mira.storage import direct,staging

RUN=ROOT/"runs/current-1719"
RESULT=ROOT/"reports/current-exact.json"
SEEDS=(17,31,97)

def features(kind):
    return TfidfVectorizer(analyzer=kind,lowercase=False,token_pattern=r"(?u)\w+|[^\w\s]" if kind=="word" else None,
            ngram_range=(1,2) if kind=="word" else (2,5),sublinear_tf=True,max_features=32768,dtype=np.float32)

def methods(train,test,labels,store):
    y=np.array([labels.index(r.model) for r in train])
    scores={}
    arrays={}
    for kind in ("word","char"):
        vec=features(kind)
        x=vec.fit_transform([r.text for r in train])
        v=vec.transform([r.text for r in test])
        clf=LogisticRegression(alpha=.2,solver="lbfgs",max_iter=300,tol=1e-5).fit(x,y)
        ensure(max(clf.n_iter_)<300,"logistic")
        scores[kind]=clf.predict_proba(v)
        arrays.update({kind+"coef":clf.coef_,kind+"bias":clf.intercept_,kind+"vocab":vec.get_feature_names_out().astype(str),
                       kind+"idf":vec.idf_})
        if kind=="word":
            for seed in SEEDS:
                mlp=MLPClassifier(hidden_layer_sizes=(32,),random_state=seed,max_iter=80,n_iter_no_change=81)
                mlp.fit(x,y)
                ensure(mlp.n_iter_==80,"epochs")
                scores[str(seed)]=mlp.predict_proba(v)
                for i in (0,1):
                    arrays[f"w{seed}_{i}"]=mlp.coefs_[i]
                    arrays[f"b{seed}_{i}"]=mlp.intercepts_[i]
    scores["scratch"]=np.mean([scores[str(s)] for s in SEEDS],axis=0)
    scores["mean"]=(scores["word"]+scores["char"]+scores["scratch"])/3
    pin=None
    if store:
        path=direct(RUN/(store+".npz"))
        with staging(path) as tmp:
            with tmp.open("wb") as f:
                np.savez_compressed(f,**arrays)
        pin=digest(path)
    return scores,pin

def measure(a,p,labels):
    y=np.array([labels.index(r.model) for r in a])
    ok=np.array([bool(r.text) for r in a])
    out={}
    hits={}
    for k,z in p.items():
        hits[k]=hit=(z.argmax(1)==y)&ok
        out[k]=dict(correct=int(hit.sum()),accuracy=float(hit.mean()),per={m:[int(hit[y==j].sum()),int((y==j).sum())]
                        for j,m in enumerate(labels) if (y==j).any()})
    return dict(n=len(a),valid=int(ok.sum()),groups=len(set(r.group for r in a)),scores=out),hits

def run(name,tr,tests,labels,store=False):
    # Publisher holdouts stay outside estimation. Within-study collision check on held prompts.
    alltest=sum(tests.values(),[])
    tr=split(tr,[r for r in alltest if r.source.startswith("prong") or r.source=="write"])
    print(name,len(tr),len(alltest),flush=True)
    p,pin=methods(tr,alltest,labels,name if store else None)
    out=dict(train=len(tr),weights=pin,labels=labels,tests={})
    start=0
    for source,a in tests.items():
        scores={k:v[start:start+len(a)] for k,v in p.items()}
        start+=len(a)
        rec,hits=measure(a,scores,labels)
        out["tests"][source]=rec
        if source=="science":
            g=np.array([r.group for r in a])
            valid=np.array([bool(r.text) for r in a])
            mask=np.array([valid[g==k].all() for k in g])
            ensure(all((g==k).sum()==4 for k in set(g)),"matched")
            paired=[r for r,m in zip(a,mask) if m]
            joint,_=measure(paired,{k:v[mask] for k,v in scores.items()},labels)
            delta=hits["mean"].astype(float)-hits["word"]
            values=np.array([delta[g==k].mean() for k in sorted(set(g[mask]))])
            ci=np.quantile(np.random.default_rng(1719).choice(values,(10000,len(values))).mean(1),[.025,.975])
            rec.update(paired=joint,gain=float(values.mean()),interval=ci.tolist())
        print(source,rec["scores"]["mean"]["accuracy"],flush=True)
    save(RUN/(name+".json"),out)
    return out

def main():
    direct(RUN).mkdir(exist_ok=True)
    a=checked()
    start=dict(revision=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(),
       dataset=digest(AUDIT),python=platform.python_version(),numpy=np.__version__,sklearn=sklearn.__version__,seeds=SEEDS,device="cpu")
    if not (RUN/"start.json").exists():
        save(RUN/"start.json",start)
    out={}
    def step(name,tr,tests,labels,store=False):
        f=RUN/(name+".json")
        if f.exists():
            ensure(file(RUN/"start.json")["dataset"]==digest(AUDIT),"data")
            out[name]=file(f)
        else:
            out[name]=run(name,tr,tests,labels,store)
    tr=[r for r in a if r.source in ("prong1","prong2","prong3")]
    tests={k:[r for r in a if r.source==k and r.model in FOUR and
              (k!="science" or r.setting==("max" if r.y==1 else "xhigh"))] for k in ("prong4","science","forms","dec")}
    step("four",tr,tests,FOUR,True)
    for k in ("prong1","prong2","prong3"):
        step(k,[r for r in tr if r.source!=k],{k:[r for r in tr if r.source==k]},FOUR)
    w=[r for r in a if r.source=="write" and r.model in SIX]
    for k in ("ctx","ed","lit","nf","en"):
        step(k,[r for r in w if not r.group.startswith(k+"-")],{k:[r for r in w if r.group.startswith(k+"-")]},SIX)
    step("six",w,{"forms":[r for r in a if r.source=="forms" and r.model in SIX]},SIX,True)
    save(RESULT,dict(start=file(RUN/"start.json"),runs=out))

if __name__=="__main__":
    with threadpool_limits(limits=1):
        main()
