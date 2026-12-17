"""Post hoc Pilot 6 diagnosis only. Never used to change assessed predictions."""
import numpy as np
from mira.pilot6.tasks import TEST,TYPES
from mira.pilot6.data import Rows
from .frozen import Frozen
from .collect import ROOT,save,LABELS


def diagnose():
    f=Frozen()
    known=f.verify()
    old=f.encode(known)
    out=dict(intercept=f.b.tolist(),types=list(TYPES),labels=LABELS[:10])
    r=Rows(TEST,[10,11],"blind")
    a=f.encode(r)
    normalized=[" ".join(t.replace(chr(96),"").split()).lower() for t in r.text]
    clean=((f.vec.transform(normalized)@f.w.T+f.b)*r.good[:,None]).reshape(*r.shape,10)
    for i in range(2):
        z=a["z"][:,i]
        ok=a["ok"][:,i]
        k=a["kind"][:,i]
        full=z.sum(1)
        def hits(scores):
            return int((scores.argmax(-1)==3).sum())
        # Same panel, same task, valid answers within a factor of 1.25 in length+1.
        both=ok&old["ok"][:,3]&(abs(a["shape"][:,i,:,0]-old["shape"][:,3,:,0])<=np.log(1.25))
        def summary(b,j):
            return dict(mean_log_length=float(b["shape"][:,j,:,0][both].mean()),
                        lfm_logit=float(b["z"][:,j,:,3][both].mean()),
                        lfm_distance=float(b["d"][:,j,:,3][both].mean()))
        out[LABELS[10+i]]=dict(first8=hits(z[:,:8].sum(1)),full=hits(full),complete=int(ok.all(1).sum()),
            complete_hits=hits(full[ok.all(1)]),no_intercept=hits(full-ok.sum(1)[:,None]*f.b),
            normalized=hits(clean[:,i].sum(1)),nearest=np.bincount(a["d"][:,i].sum(1).argmin(-1),minlength=10).tolist(),
            omit=[hits(full-z[k==t]) for t in range(10)],
            mean_logit=[float(z[k==t,3].mean()) for t in range(10)],
            matched=int(both.sum()),matched_unknown=summary(a,i),matched_known=summary(old,3))
    save(ROOT/"reports/pilot7-diagnosis.json",out)
    for label in LABELS[10:12]:
        print(label,out[label])


if __name__=="__main__":
    diagnose()
