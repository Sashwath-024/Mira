"""Read-only reconstruction of the Pilot 5 error. No P6 training data."""
import numpy as np
from scipy.special import softmax
from threadpoolctl import threadpool_limits
from mira.pilot5.models import training,Bank
from mira.pilot5.evidence import Blocks,TEST
from mira.pilot5.tasks import TYPES
from .collect import ROOT,file,save,ensure,digest


def investigate():
    report=file(ROOT/"reports/pilot5.json")
    folder=ROOT/"runs"/next(iter(report["runs"]))
    ensure(digest(folder/"decisions.npz")==report["hashes"]["decisions.npz"],"source")
    a,b,c=training()
    analysis={}
    with np.load(folder/"decisions.npz",allow_pickle=False) as original:
        for variant,second in (("control",b),("raw",c)):
            bank=Bank(a,second)
            out=analysis[variant]={}
            for env in ("base","tight","new"):
                block=Blocks(TEST,range(8),env)
                logits=bank.predict(block)["raw"]
                t=report["scenarios"][env]["8"]["methods"][variant]["temperature"]
                ensure(np.allclose(logits.sum(2)/t,original[f"{env}-8-{variant}"]),"failed reconstruction")
                score=logits[:,1]
                kinds=block.kinds.reshape(block.shape)[:,1]
                text=block.texts.reshape(block.shape)[:,1]
                cols=[]
                diag={}
                for kind in TYPES:
                    mask=kinds==kind
                    v=score[mask]
                    margin=v[:,1]-v[:,2]
                    cols.append(margin)
                    temp=score.sum(1)-v
                    diag[kind]=dict(mean=float(margin.mean()),negative=int((margin<0).sum()),
                        mean_chars=float(np.mean([len(s) for s in text[mask]])),
                        recall_if_omitted=float((temp.argmax(1)==1).mean()))
                x=np.stack(cols,axis=1)
                z=x.sum(1)
                cov=np.cov(x,rowvar=False)
                risk={}
                for divisor in (1,2,4,8):
                    prob=softmax(score.sum(1)/t/divisor,axis=1)
                    right=prob.argmax(1)==1
                    risk[divisor]=dict(hits=int(right.sum()),confident_errors=int((~right&(prob.max(1)>=.9)).sum()))
                out[env]=dict(kinds=diag,mean=float(z.mean()),negative=int((z<0).sum()),
                    variance_ratio=float(np.var(z,ddof=1)/np.trace(cov)),temperature=t,rescaling=risk)
                print(variant,env,round(z.mean(),3),int((z<0).sum()),round(out[env]["variance_ratio"],3),risk)
    save(ROOT/"reports/pilot6-retrospective.json",analysis)


if __name__=="__main__":
    with threadpool_limits(1):
        investigate()
