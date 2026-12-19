"""Local short-session rankings. The expanded gallery is forced choice only."""
import numpy as np
from mira.pilot8.tasks import GRID
from .evaluate import (ROOT,RESULT,ALL,model,scores,library,verified_index,ensure,file,digest,direct,slot,RANK,MASK)
from .expand import clean,compare,refs,oss,qwen


class Quick:
    def __init__(self,panel=28,expanded=False):
        self.panel=panel
        self.expanded=expanded
        self.labels=[a["label"] for a in ALL[:10]]
        self.model=model()
        h=verified_index()
        if expanded:
            ensure(panel in oss.PANELS,"panel")
            modules=[oss,qwen]
            report=file(ROOT/"reports/pilot10-both.json")
            import json,hashlib
            for mod in modules:
                name=mod.SRC["label"]
                index=file(ROOT/f"data/pilot10-{name}-index.json")
                ensure(hashlib.sha256(json.dumps(index,sort_keys=True).encode()).hexdigest()==report[name]["dataset"],"index")
                for r in (0,1):
                    p=mod.path(panel,r)
                    ensure(digest(p)==index[p.name],"reference")
            self.bank=refs(h,panel,modules)
            self.labels=report["labels"]
            self.order=oss.slots(panel)
        else:
            ensure(panel in range(28,60),"panel")
            self.order=[int(list(slot(panel)).index(i)) for i in file(RANK)["order"]]
            self.bank=library(h,panel)[:,:,self.order]
        self.questions=[GRID[panel][k]["question"] for k in self.order]

    def identify(self,answers):
        n=len(answers)
        ensure(n in (1,2,3,4,8) and n<=len(self.order),"budget")
        values=[]
        for i,t in enumerate(answers):
            ensure(type(t) is str and t.strip() and len(t)<=8192,"answer")
            masked=clean(t) if self.expanded else MASK.sub("[redacted]",t)
            a=compare(self.bank[:,:,i],[masked],GRID[self.panel][self.order[i]])
            values.append(scores(a,self.model)[0])
        v=np.mean(values,axis=0)
        if not self.expanded and v.max()<file(RESULT)["budgets"][str(n)]["ranked"]["cut"]:
            return []
        return [self.labels[j] for j in np.argsort(-v,kind="stable")[:3]]
