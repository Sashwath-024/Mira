"""Offline experimental single-answer detector with the fixed 947 screen."""

class Detector:
    def __init__(self):
        from . import reject947 as gate, fingerprint944 as net
        self.net=net
        net.torch.set_num_threads(1)
        fit=net.file(net.META)
        meta=net.file(gate.REPORT)
        net.ensure(net.digest(net.ART)==fit["sha"] and net.digest(gate.ART)==meta["sha"],"artifacts")
        with net.np.load(net.ART,allow_pickle=False) as data:self.params=dict(data)
        with net.np.load(gate.ART,allow_pickle=False) as data:self.w,self.b=data["w"],data["b"]
        self.cut=meta["fit"]["cuts"]["screen"]

    def compare(self,raw):
        net=self.net
        text=net.v.clean(raw)
        if not text:return "No estimate. Empty, filtered or too long.",""
        x=net.features([text])
        with net.threadpool_limits(1):
            scores,_,_=net.predict(x,self.params)
            score=(net.scale(x,self.params)@self.w+self.b)[0]
        name=net.TARGETS[scores["neural"][0].argmax()]
        if score<self.cut:return "Inconclusive   /   screen declined",name
        return "Tentative match   /   "+name,name

if __name__=="__main__":
    from .lab import main
    main(neural=True)
