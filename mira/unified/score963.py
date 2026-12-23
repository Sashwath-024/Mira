"""Compare systems on questions and publishers that never entered training. Choices use calibration rows only."""
import gzip,json,sys
from collections import Counter
import numpy as np
from . import bank962,train962 as t,roster962 as ro
from .train962 import K,FAM,ROOT,target,r,q,sol958,net,ex
from .score962 import fuse,unknown,retain,frozen
from .collect963 import RAW
from .transfer963 import bank,measure
REPORT=ROOT/"reports/score963.json";CACHE=RAW/"logits963.npz"

def sets():
    """name -> ids, features, texts. Texts come from local caches keyed by token."""
    ids,keep,x=bank962.read();out={}
    text={}
    for p in bank962.OUT.glob("*.jsonl.gz"):
        if not p.name.startswith(("neg_train","confirm")):text.update({row[2]:row[3] for row in bank962.load(p) if row[0]!="train"})
    with gzip.open(RAW/"text963.jsonl.gz","rt",encoding="utf-8") as f:text.update({a[5]:a[6] for a in map(json.loads,f)})
    for n in ("sol958","receipt957","project953","strict956","team949"):
        with gzip.open(RAW/("text-"+n+".json.gz"),"rt",encoding="utf-8") as f:text.update(json.load(f))
    whole=ids[:,3]=="whole";known=ids[:,0]=="known"
    pick={"speech cal":known&(ids[:,1]=="cal"),"speech cal none":ids[:,0]=="neg_cal","SpeechMap":known&(ids[:,1]=="test"),
          "new families":ids[:,0]=="family","new siblings":ids[:,0]=="sibling"}
    for k,m in pick.items():
        ix=np.flatnonzero(m&whole&keep)
        if k=="speech cal":ix=ix[::3]
        out[k]=ids[ix],np.asarray(x[ix],np.float32)
    b,bx=bank("bank")
    out["bench cal"]=b[b[:,1]=="cal"],bx[b[:,1]=="cal"];out["bench"]=b[b[:,1]=="test"],bx[b[:,1]=="test"]
    parts=r.inputs();out["team cal"]=parts["team_cal"];out["team"]=parts["team_test"]
    for k,m in (("AgentLogs",q.p),("research",q.prior),("neon and controls",q),("sol",sol958)):
        a=r.load(m.ART,m.REPORT);out[k]=a["ids"],a["x"]
    from .yale963 import texts
    y,yx=bank("yale");out["yale"]=y,yx;text.update(texts())
    from .transfer949 import ev,ex as e
    text.update({e.token(a.text):a.text for a in ev.panels()[1]["forms"]});out["forms"]=parts["forms"]
    res={}
    for k,(i,xx) in out.items():
        ok=np.array([tok in text for tok in i[:,5]]);res[k]=i[ok],np.asarray(xx[ok],np.float32),[text[tok] for tok in i[ok,5]]
        if not ok.all():print(k,"without text",int((~ok).sum()))
    return res

def main():
    data=sets()
    names=list(data)
    systems={}
    for tag,art in (("hash without bench",ex.RUN/"model962.npz"),("hash",ex.RUN/"model963.npz")):
        m,mean,sd=t.models(art);systems[tag]={k:fuse(t.predict(m,v[1],mean,sd),"network") for k,v in data.items()}
    from . import encoder963 as en
    if en.CKPT.exists():
        if not CACHE.exists() or "--fresh" in sys.argv:
            m=en.trained();np.savez(CACHE,**{k:en.predict(v[2],m) for k,v in data.items()})
        with np.load(CACHE) as a:enc={k:a[k] for k in names}
        norm=lambda z:z-np.logaddexp.reduce(z,1,keepdims=True)
        systems["encoder"]={k:norm(v) for k,v in enc.items()}
        for w in (.35,.5,.65):systems[f"both {w}"]={k:norm(w*systems["encoder"][k]+(1-w)*systems["hash"][k]) for k in names}
    cals=("speech cal","bench cal","team cal");Y={k:np.array([target(m) for m in v[0][:,4]]) for k,v in data.items()}
    out=dict(calibration={},tests={})
    for s,Z in systems.items():
        acc=[float((Z[k][:,:K].argmax(1)==Y[k])[Y[k]<K].mean()) for k in cals]
        row={}
        for u in unknown(Z["yale"][:1]):
            sc={k:unknown(Z[k])[u] for k in (*cals,"speech cal none")}
            cut=retain([sc[k][Y[k]<K] for k in cals]);neg=data["bench cal"][0][:,0]=="outside"
            row[u]=[cut,float((sc["speech cal none"]>=cut).mean()),float((sc["bench cal"][neg]>=cut).mean())]
        out["calibration"][s]=dict(exact=acc,rejection=row)
        print(s,np.round(acc,3),{u:np.round(v,3).tolist() for u,v in row.items()})
    best=max((s for s in systems if s!="hash without bench"),key=lambda s:np.mean(out["calibration"][s]["exact"]))
    rej=lambda s:min(out["calibration"][s]["rejection"].items(),key=lambda kv:kv[1][1]+kv[1][2])
    out["chosen"]=[best,rej(best)[0]];print("chosen",out["chosen"])
    for s,Z in systems.items():
        if s.startswith("both") and s!=best:continue
        u,(cut,*_)=rej(s);out["tests"][s]={}
        for k in names:
            if "cal" in k:continue
            i,x,_t=data[k];d=measure(i,x,Y[k],Z[k],unknown(Z[k])[u]>=cut,compare=s==best);out["tests"][s][k]=d
            print(s,"|",k,{a:b for a,b in d.items() if a in ("known","correct","family","kept","kept_correct") and d["known"] or a.startswith("accepted") or a.startswith("shared") and s==best})
    REPORT.write_text(json.dumps(out,indent=1),encoding="utf-8",newline="\n")
if __name__=="__main__":main()
