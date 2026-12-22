"""Paired screen and identity check for the installed configurations."""
from . import delta951 as d,neon952 as n
from .delta951 import run,net,np,ROOT,ag,threadpool_limits
REPORT=ROOT/"reports/paired952.json"

def main():
    old=run.load(net.ART,net.META)
    new=run.load(run.ART,run.REPORT)
    base=run.load(run.gate.ART,run.gate.REPORT)
    cuts=run.file(run.REPORT)["cuts"]
    out={}
    for k,art,meta in (("agent",d.ART,d.REPORT),("neon",n.ART,n.REPORT)):
        data=run.load(art,meta)
        for tier in sorted(set(data["ids"][:,3].tolist())):
            ix=data["ids"][:,3]==tier
            ids,x=data["ids"][ix],data["x"][ix]
            y=run.ev.targets(ids)
            known=y>=0
            result=out[k+"/"+tier]=dict(known=int(known.sum()),outside=int((~known).sum()))
            sx=net.scale(x,old)
            for name,p,w,b,cut in (("original",old,base["w"],base["b"],cuts["original"]),
                                    ("expanded",new,new["gate_w"],new["gate_b"],cuts["mixed"])):
                hit=net.predict(x,p)[0]["neural"].argmax(1)==y
                keep=sx@w+b>=cut
                sessions=np.unique(ids[known,2])
                result[name]=dict(correct=int(hit.sum()),retained=int((keep&known).sum()),hits=int((keep&hit).sum()),
                      accepted=int((keep&~known).sum()),known_sessions=len(sessions),
                      session_mean=float(np.mean([hit[ids[:,2]==s].mean() for s in sessions])) if len(sessions) else None)
    print(out)
    ag.record(REPORT,out)

if __name__=="__main__":
    net.torch.set_num_threads(1)
    with threadpool_limits(1):main()
