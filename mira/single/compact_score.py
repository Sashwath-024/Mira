"""Audit the one-message probe. No answer files leave the local directory."""
import numpy as np
from .compact import SOURCES,DEST,design,bank,path,MESSAGE,CAP,valid,ensure,file,digest,save,ROOT
from mira.pilot10.expand import compare,scores,model,clean


def main():
    ensure(file(DEST/"lock.json")==design() and file(DEST/"bank.json")==bank(),"bank")
    sessions=set()
    rows=[]
    files={}
    stats=[]
    for r in range(3):
        texts=[]
        for m in range(14 if r==2 else 12):
            f=path(r,m)
            a=file(f)
            files[f.name]=digest(f)
            ensure((a["r"],a["m"])==(r,m) and a["identity"]["source"]==SOURCES[m] and
                   a["session"] not in sessions,"role")
            sessions.add(a["session"])
            v=a["row"]
            ok=valid(v,MESSAGE,130750+r,.7,CAP)
            texts.append(clean(v["text"]) if ok else "")
            stats.append(dict(draw=r,source=m,valid=ok,characters=len(v["text"]),stop=v["stop"],tokens=v["output"]))
        rows.append(texts)
    ensure({p.name for p in DEST.iterdir()}==set(files)|{"lock.json","bank.json"},"grid")
    refs=np.array(rows[:2],object).T
    q=np.array(rows[2],object)
    a=compare(refs,q,dict(kind="generic",answer=None))
    result=dict(labels=[x["label"] for x in SOURCES],stats=stats,files=files,methods={})
    for name,v in (("verifier",scores(a,model())),("cosine",a["cosine"])):
        pred=np.where((q!="")&a["ok"].any(1),np.where(a["ok"],v,-np.inf).argmax(-1),-1)
        result["methods"][name]=dict(correct=int((pred[:12]==np.arange(12)).sum()),pred=pred.tolist())
    save(ROOT/"reports/single-compact.json",result)
    print(result["methods"],sum(v["valid"] for v in stats))


if __name__=="__main__":
    main()
