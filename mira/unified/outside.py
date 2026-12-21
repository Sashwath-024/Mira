"""Matched coverage comparison for structured outputs only."""
from .transfer import panels,NEW,ex,screen,Counter,threadpool_limits,OUT,np,ROOT,file,save,ensure,LogisticRegression
from .rise import TASKS
RESULT=ROOT/"reports/transfer-rejection.json"

def gate(a,ts,negatives=OUT):
    y=np.array([r.model not in negatives for r in a])
    counts=Counter(r.model for r in a)
    ensure(len(counts)==19+len(negatives) and set(negatives)<=counts.keys(),"classes")
    w=np.array([len(a)/2/(19 if b else len(negatives))/counts[r.model] for r,b in zip(a,y)])
    values=[]
    for k in ("word","char"):
        vec=ex.features(k)
        x=vec.fit_transform([r.text for r in a])
        clf=LogisticRegression(alpha=.2,max_iter=400).fit(x,y,sample_weight=w)
        ensure(max(clf.n_iter_)<400,"fit")
        values.append(clf.decision_function(vec.transform(ts)))
    return np.mean(values,0)

def matched(scores,ok,known,n):
    if not n:return np.zeros(len(ok),bool)
    cut=np.sort(scores[known&ok])[-n]
    return ok&(scores>=cut)

def compare(a,values,cut,old,pars,params):
    ts=[r.text for r in a]
    d,p,s,*_=screen.extract(old,pars,ts)
    baseline=screen.membership(d,s,params)
    ok=np.array(list(map(bool,ts)))
    y=np.array([r.y for r in a])
    known=y!=3
    take=ok&(values>=cut)
    groups={m:np.array([r.model==m for r in a]) for m in set(r.model for r in a)}
    groups.update(known=known,new=np.isin([r.model for r in a],NEW),exposed=np.isin([r.model for r in a],OUT))
    for j in range(3):groups["family"+str(j)]=y==j
    result={}
    for name,b in [("specialist",take),("screen",ok&(baseline>=params["cut"])),
                   ("matched",matched(baseline,ok,known,int((take&known).sum())))]:
        result[name]={m:[int(g.sum()),int((ok&g).sum()),int((b&g).sum()),int((b&g&(p==y)).sum())] for m,g in groups.items()}
        print(name,*(result[name][k] for k in ("known","new","exposed")))
    return result

def main():
    train,test,extra,_=panels()
    tasks=list(TASKS)[:5]
    cal=[r for r in train["rise"] if r.source=="book_advert_xml"]
    tests={k:test[k]+extra[k] for k in ex.HOLD}
    for k,a in tests.items():
        ensure(all(len({r.model for r in a if r.group==g})==27 for g in {r.group for r in a}),"alignment")
    protected={ex.token(r.text) for r in cal+sum(tests.values(),[]) if r.text}
    a=[r for r in train["rise"]+sum([extra[k] for k in tasks],[]) if r.source in tasks and r.text and ex.token(r.text) not in protected]
    values=gate(a,[r.text for r in cal+sum(tests.values(),[])])
    cut=float(np.quantile(values[:len(cal)],.3))
    result=dict(fit=len(a),cal=len(cal),cut=cut,tests={})
    old,_=screen.restore()
    pars=screen.load(file(screen.REPORT))
    params=screen.reload(file(screen.RESULT))
    i=len(cal)
    for k,b in tests.items():
        print(k,flush=True)
        result["tests"][k]=compare(b,values[i:i+len(b)],cut,old,pars,params)
        i+=len(b)
    if RESULT.exists():ensure(result==file(RESULT),"replay")
    else:save(RESULT,result)
if __name__=="__main__":
    with threadpool_limits(1):main()
