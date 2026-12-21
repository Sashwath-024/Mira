"""Response-only inference; no disk or network writes."""
from .chat import restore,load,REPORT,file
from .screen import extract,membership,reload,RESULT
from .exact import Unified,TARGETS,canonical
from mira.current.data import mask

class Detector:
    def __init__(self):
        self.model=Unified()
        meta=file(REPORT)
        self.chat=load(meta)
        self.member=reload(file(RESULT))
        self.old,_=restore()

    def compare(self,raw):
        text=mask(raw)
        if not text.strip():
            return "Use one visible reply of 1 to 32,768 characters.",""
        d,y,support,_,_,_=extract(self.old,self.chat,[text])
        take=membership(d,support,self.member)>=self.member["cut"]
        name=("GPT","Claude","Gemini")[y[0]]
        family=("Closest family   /   "+name) if take[0] else "Family   /   Inconclusive"
        # Canonicalize structured document objects consistently with RISE.
        ts=[canonical(text)]
        z=self.model.scores(ts)["mean"][0]
        forced=TARGETS[int(z.argmax())] if z.max()>z.min() else "No matching features"
        return family,forced
