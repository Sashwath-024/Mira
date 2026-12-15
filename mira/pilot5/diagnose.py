"""Post hoc decomposition of the frozen linear margins. No model selection."""
import argparse,re
import numpy as np
from scipy.special import softmax
from threadpoolctl import threadpool_limits
from .evidence import Blocks,LABELS,TEST,CAL
from .tasks import TYPES
from .models import training,Bank
from .search import DEST,fingerprint
from .collect import ROOT,ensure,save,file,digest,direct
from .stats import temperature,rejection


def inspect(folder):
    result=file(folder/"results.json")
    ensure(digest(folder/"decisions.npz")==result["hashes"]["decisions.npz"],"decisions")
    a,_,b=training()
    bank=Bank(a,b)
    ensure(fingerprint(bank)==file(DEST/"search.json")["baseline"],"augmented fit")
    report={}
    private={}
    with np.load(folder/"decisions.npz",allow_pickle=False) as z:
        for mode in ("base","tight","new"):
            cells=Blocks(TEST,range(8),mode)
            scores=bank.predict(cells)["raw"]
            stored=z[mode+"-8-raw"]
            temp=result["scenarios"][mode]["8"]["methods"]["raw"]["temperature"]
            ensure(np.allclose(scores.sum(2)/temp,stored),"linear reconstruction")
            report[mode]={}
            for i,j in [(1,2),(2,1),(1,6),(6,1),(5,6),(6,5),(4,3),(3,4)]:
                rows={}
                for kind in TYPES:
                    take=(cells.kinds==kind)&(cells.labels==i)
                    text=cells.texts[take&cells.good]
                    values=scores.reshape(-1,8)[take]
                    rows[kind]=dict(usable=len(text),mean_chars=float(np.mean(list(map(len,text)))),
                        fences=sum(t.strip().startswith("```") for t in text),
                        margin=float((values[:,i]-values[:,j]).mean()))
                report[mode][LABELS[i]+"-"+LABELS[j]]=dict(tasks=rows,
                    margin=float((scores[:,i,:,i]-scores[:,i,:,j]).sum(1).mean()),
                    mistaken_for_other=int((stored[:,i].argmax(-1)==j).sum()),
                    overconfident_wrong=int(((stored[:,i].argmax(-1)!=i)&(softmax(stored[:,i],1).max(1)>=.9)).sum()))
    # Refit the predeclared family-omission baseline to retain inspectable logits.
    ids=[0,1,2,5,6,7]
    a,_,b=training(ids)
    omitted=Bank(a,b)
    def raw(p,m,e):
        return omitted.predict(Blocks(p,m,e))["raw"].sum(2)
    t=temperature(np.concatenate([raw(CAL,ids,e) for e in ("base","tight")]))
    for e in ("base","tight","new"):
        x,y=raw(TEST,ids,e)/t,raw(TEST,[3,4],e)/t
        private[e+"-known"],private[e+"-unknown"]=x,y
        ensure(rejection(x,y)==result["family_omission"]["scenarios"][e],"omission mismatch")
    f=direct(folder/"omitted.npz")
    if not f.exists():
        with f.open("xb") as out:
            np.savez_compressed(out,**private)
    with np.load(f,allow_pickle=False) as archive:
        ensure(all(np.array_equal(archive[k],v) for k,v in private.items()),"omission logits")
    report["omission_hash"]=digest(f)
    save(ROOT/"reports/pilot5-margins.json",report)
    for mode in ("base","tight","new"):
        for pair in ("Qwen500-Coder500","Coder500-Qwen500"):
            row=report[mode][pair]
            print(mode,pair,round(row["margin"],2),row["overconfident_wrong"],
                  [(k,round(v["margin"],2)) for k,v in row["tasks"].items()],row["tasks"]["code"]["fences"])


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("run")
    name=parser.parse_args().run
    ensure(re.fullmatch("p5-[0-9]+",name),"run")
    with threadpool_limits(1):
        inspect(direct(ROOT/"runs"/name))
