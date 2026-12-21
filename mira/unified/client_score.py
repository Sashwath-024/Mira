"""Score the previously counted Codex sample under frozen rules."""
from .matched import work,codex,ex,ROOT,file,save,ensure,predict,digest,TARGETS,xlogy,np,refit,threadpool_limits
from concurrent.futures import ThreadPoolExecutor
from collections import Counter

REPORT=ROOT/"reports/client938.json"

def read(item):
    def parse(data):
        result=codex(data,True)
        return Counter(),[result] if result and result[1] else []
    return work.download(item,parse)[1]

def main():
    ensure(digest(work.SURVEY)==work.PIN,"survey")
    sources=file(ROOT/"reports/matched938b.json")["developer"]["sources"]
    [(k,v,l,names,files)]=[r for r in file(work.SURVEY) if r[0] in sources]
    items=[[k,v,l,n,key,p] for p,n,key in files]
    ensure(sum(a[3] for a in items)<32000000,"size")
    samples={}
    with ThreadPoolExecutor(3) as pool:
        for a in pool.map(read,items):
            for m,t in a:samples.setdefault(ex.token(t),(m,t))
    labels,ts=zip(*samples.values())
    ensure(Counter(labels)==sources[k],"replay")
    out=dict(source=k,revision=v,license=l,counts=sources[k])
    for name,z in predict(list(ts)).items():
        hit=z.argmax(1)==np.array([TARGETS.index(m) for m in labels])
        r=out[name]=dict(correct=int(hit.sum()))
        for method,s in (("maximum",z.max(1)),("entropy",xlogy(z,z).sum(1))):
            take=s>=file(refit.REPORT)["pi"][name][method]["cut"]
            r[method]=dict(retained=int(take.sum()),correct=int((take&hit).sum()))
    print(out)
    if REPORT.exists():ensure(file(REPORT)==out,"replay")
    else:save(REPORT,out)

if __name__=="__main__":
    with threadpool_limits(1):work.guarded(main)
