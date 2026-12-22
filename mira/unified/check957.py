"""Fixed comparison on strict development files. Count both identities after both gates."""
from . import receipt957 as q,screen954 as s
from .screen954 import net,ag,r,ev,np,ex,ROOT,file,digest,ensure,threadpool_limits

def main():
    old=r.load(net.ART,net.META)
    base=r.load(r.ART,r.REPORT)
    new=r.load(ex.RUN/"conditional954.npz",ROOT/"reports/conditional954.json")
    path=ex.RUN/"screen954.npz"
    ensure(digest(path)==file(ROOT/"reports/conditional954.json")["screen_sha"],"pin")
    with np.load(path,allow_pickle=False) as a:
        gates=dict(original=(base["gate_w"],base["gate_b"],file(r.REPORT)["cuts"]["mixed"]),
                   expanded=(a["w"],a["b"],a["cut"]))
    out={}
    from . import sol958
    for key,source in (("project",q.p),("strict",q.prior),("supplement",q),("sol",sol958)):
        if not source.ART.exists():continue
        bank=r.load(source.ART,source.REPORT)
        ids,x=bank["ids"],bank["x"]
        y=ev.targets(ids)
        a=out[key]=s.compare(ids,x,old,base,new,gates,key)
        a["known_groups"]=len(set(ids[y>=0,2]))
        a["joint"]={}
        for label,model in (("949",base),("954",new)):
            hits=net.predict(x,model)[0]["neural"].argmax(1)==y
            a["joint"][label]={k:int((hits&(net.scale(x,old)@w+b>=cut)).sum()) for k,(w,b,cut) in gates.items()}
        print(key,a["known_groups"],a["joint"])
    if "sol" in out:ag.record(ROOT/"reports/check958.json",out.pop("sol"))
    ag.record(ROOT/"reports/check957.json",out)
if __name__=="__main__":
    net.torch.set_num_threads(1)
    with threadpool_limits(1):main()
