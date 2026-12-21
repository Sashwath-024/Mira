"""Private inference from pinned numeric arrays. No chat history or service calls."""
from scipy.special import softmax
from .exact import np,features,SEEDS,RUN,RESULT,file,digest,ensure,direct
from .family import restore,restore_current,infer
from .data import mask
from .consensus import REPORT,decision,RESULT as FAMILY

class Panel:
    def __init__(self,name):
        ensure(name in ("four","six"),"panel")
        info=file(RESULT)["runs"][name]
        self.names=info["labels"]
        path=direct(RUN/(name+".npz"))
        ensure(digest(path)==info["weights"],"weights")
        with np.load(path,allow_pickle=False) as a:
            self.a=dict(a)
        self.vec={}
        for kind in ("word","char"):
            v=features(kind)
            v.set_params(vocabulary=self.a[kind+"vocab"].tolist())
            v.fit(["initialization"])
            v.idf_=self.a[kind+"idf"]
            self.vec[kind]=v

    def scores(self,texts):
        logits=[]
        a=self.a
        for kind,v in self.vec.items():
            x=v.transform(texts)
            logits.append(softmax(x@a[kind+"coef"].T+a[kind+"bias"],axis=1))
            if kind=="word":
                mlp=[]
                for seed in SEEDS:
                    z=np.maximum(x@a[f"w{seed}_0"]+a[f"b{seed}_0"],0)
                    mlp.append(softmax(z@a[f"w{seed}_1"]+a[f"b{seed}_1"],axis=1))
                logits.append(np.mean(mlp,axis=0))
        return sum(logits)/3

class Detector:
    def __init__(self):
        self.models,_=restore()
        self.pars,self.cuts=restore_current()
        info=file(REPORT)
        ensure(info["sha"]==digest(FAMILY),"decision rule")
        self.threshold=info["threshold"]
        self.panels={}

    def check(self,text,mode):
        t=mask(text)
        if not t.strip():
            return "Use a visible answer of 1 to 32,768 characters."
        if mode=="family":
            winner,s=decision(infer(self.models,self.pars,[t]))
            if s[0]<self.threshold:
                return "Inconclusive"
            return "Closest family   /   "+("GPT","Claude","Gemini")[winner[0]]
        if mode not in self.panels:
            self.panels[mode]=Panel(mode)
        panel=self.panels[mode]
        return "Forced guess   /   "+panel.names[panel.scores([t])[0].argmax()]
