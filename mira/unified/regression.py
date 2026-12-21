"""Descriptive closed-set replay. Keep the sealed test unused."""
from .matched import predict,PAIR,ROOT,TARGETS,ensure,file,save,np,threadpool_limits
from .transfer import panels
REPORT=ROOT/"reports/regression938.json"

def main():
    _,test,_,_=panels()
    previous=file(ROOT/"reports/transfer-results.json")
    out={}
    for task,a in test.items():
        y=np.array([TARGETS.index(r.model) for r in a])
        other=~np.isin(y,PAIR)
        ok=np.array([bool(r.text) for r in a])
        z=predict([r.text for r in a])
        old,new=[(z[k].argmax(1)==y)&ok for k in ("original","full")]
        ensure(old.sum()==previous[task]["previous"]["correct"],"replay")
        out[task]=dict(n=len(a),valid=int(ok.sum()),original=int(old.sum()),full=int(new.sum()),
            other=int(other.sum()),other_gains=int((other&~old&new).sum()),other_losses=int((other&old&~new).sum()))
        print(task,out[task])
    if REPORT.exists():ensure(file(REPORT)==out,"regression replay")
    else:save(REPORT,out)

if __name__=="__main__":
    with threadpool_limits(1):main()
