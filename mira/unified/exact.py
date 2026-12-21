"""Sparse, panel-conditional multinomial learning with one shared 20-way output."""
import platform,subprocess,re
from collections import Counter,defaultdict
import numpy as np
from scipy.optimize import minimize
from threadpoolctl import threadpool_limits
from mira.diverse.linear import loss
from mira.current.exact import features
from mira.current.data import checked,Row,split
from mira.fresh.data import token
from .rise import rows,TARGETS,OUT,ROOT,BASE,digest,ensure,direct,json,file,save,staging,h,PLAN
from .chat import RUN

ART=RUN/"twenty.npz"
REPORT=ROOT/"reports/unified-exact.json"
AUDIT=ROOT/"reports/unified-audit.json"
HOLD=("magazine_pages","general_meeting_minutes")

def canonical(t):
    if t.strip().startswith(("[","{")):
        try:
            return json.dumps(json.loads(t),sort_keys=True,ensure_ascii=False,separators=(",",":"))
        except (ValueError,RecursionError):pass
    return t

def collect():
    prior=checked()
    test=defaultdict(list)
    train=defaultdict(list)
    for r in prior:
        if r.model not in TARGETS:continue
        if r.source in ("prong1","prong2","prong3"):train["choice"].append(r)
        elif r.source=="write":train["write"].append(r)
        elif r.source in ("prong4","science","forms"):test[r.source].append(r)
    train["choice"]=split(train["choice"],test["prong4"])
    audit=Counter()
    settings=Counter()
    raw=[]
    for task,k,m,t,status in rows():
        audit["status/"+status]+=1
        raw.append([task,k,m,h(t),status])
        if m in OUT:continue
        r=Row(task,k,"rise",m,canonical(t))
        if not t:audit["empty/"+task]+=1
        if task in HOLD:test[task].append(r)
        else:train["rise"].append(r)
    protected={token(r.text) for s in HOLD for r in test[s] if r.text}
    ensure(not ({r.group for r in train["rise"]}&{r.group for s in HOLD for r in test[s]}),"items")
    filtered=[]
    for r in train["rise"]:
        if r.text and token(r.text) in protected:
            audit["prefix_excluded"]+=1
        else:filtered.append(r)
    train["rise"]=filtered
    repeated={}
    for k,a in [*train.items(),*test.items()]:
        same=defaultdict(set)
        for r in a:
            if r.text:same[h(r.text)].add(r.model)
        repeated[k]=dict(attempts=len(a),nonempty=sum(bool(r.text) for r in a),
            distinct=len(same),shared=sum(len(s)>1 for s in same.values()),groups=len(set(r.group for r in a)))
    for k in train:
        train[k]=[r for r in train[k] if r.text]
        settings.update(r.model for r in train[k])
    ensure(set(settings)==set(TARGETS) and len(TARGETS)==20,"enrollment")
    save(AUDIT,dict(counts=settings,audit=audit,duplicates=repeated,grid=digest(PLAN),
                    projection=h(json.dumps(raw)),prior=digest(ROOT/"reports/current-input.json")))
    return train,test

def design(train):
    ts=[]; y=[]; w=[]; masks=[]
    for a in train.values():
        n=Counter(r.model for r in a)
        for r in a:
            ts.append(r.text)
            y.append(TARGETS.index(r.model))
            w.append(2000/len(n)/n[r.model])
            masks.append([m in n for m in TARGETS])
    return ts,np.array(y),np.array(w),np.array(masks)

def fit(train,art=ART):
    ts,y,w,mask=design(train)
    out={}
    stats={}
    for kind in ("word","char"):
        vec=features(kind)
        x=vec.fit_transform(ts).astype(np.float64)
        def objective(v):
            z=x@v.reshape(x.shape[1],20)
            val,g=loss(z,y,w,mask)
            return val+.5*(v@v),(x.T@g).ravel()+v
        res=minimize(objective,np.zeros(x.shape[1]*20),method="L-BFGS-B",jac=True,
                     options=dict(maxcor=5,ftol=1e-8,maxiter=140))
        ensure(np.isfinite(res.fun) and (res.success or res.nit==140),"fit")
        out[kind+"coef"]=res.x.reshape(x.shape[1],20)
        out[kind+"idf"]=vec.idf_
        # UTF-8 JSON encoded as bytes avoids variable-size pickle/object arrays.
        out[kind+"vocab"]=np.frombuffer(json.dumps(vec.get_feature_names_out().tolist()).encode(),dtype=np.uint8)
        stats[kind]=dict(iterations=int(res.nit),success=bool(res.success),dimensions=x.shape[1])
        print(kind,stats[kind],flush=True)
    with staging(art) as tmp:
        with tmp.open("wb") as f:np.savez_compressed(f,**out)
    return stats

class Unified:
    def __init__(self,meta=None,art=ART):
        if meta is None:meta=file(REPORT)
        ensure(digest(art)==meta["sha"],"twenty weights")
        self.parts={}
        with np.load(art,allow_pickle=False) as a:
            for k in ("word","char"):
                vec=features(k).set_params(vocabulary=json.loads(a[k+"vocab"].tobytes()))
                vec.fit(["initialization"])
                vec.idf_=a[k+"idf"]
                self.parts[k]=(vec,a[k+"coef"])
    def scores(self,ts):
        v={k:vec.transform(ts)@w for k,(vec,w) in self.parts.items()}
        v["mean"]=(v["word"]+v["char"])/2
        return v

def evaluate(model,rows):
    y=np.array([TARGETS.index(r.model) for r in rows])
    valid=np.array([bool(r.text) for r in rows])
    scores=model.scores([r.text for r in rows])
    result={}
    for k,z in scores.items():
        hit=(z.argmax(1)==y)&valid
        per={TARGETS[j]:dict(n=int((y==j).sum()),correct=int(hit[y==j].sum()),valid=int(valid[y==j].sum()))
             for j in np.unique(y)}
        result[k]=dict(n=len(rows),correct=int(hit.sum()),macro=float(np.mean([a["correct"]/a["n"] for a in per.values()])),
              per=per,valid=int(valid.sum()),predicted=Counter(TARGETS[j] for j in z[valid].argmax(1)))
    return result

def main():
    direct(RUN).mkdir(exist_ok=True)
    train,test=collect()
    if REPORT.exists():
        meta=file(REPORT)
        ensure(meta["inputs"]==digest(AUDIT),"data")
    else:
        stats=fit(train)
        meta=dict(sha=digest(ART),inputs=digest(AUDIT),stats=stats,labels=list(TARGETS),device="cpu",
            python=platform.python_version(),revision=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip())
    model=Unified(meta)
    results={}
    for k,a in test.items():
        results[k]=evaluate(model,a)
        print(k,len(a),[v["correct"] for v in results[k].values()],flush=True)
    if REPORT.exists():ensure(results==meta["tests"],"replay")
    else:save(REPORT,dict(**meta,tests=results))

if __name__=="__main__":
    with threadpool_limits(limits=1):main()
