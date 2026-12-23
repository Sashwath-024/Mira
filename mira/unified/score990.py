"""970 beside 973 for all three answers. The final is read only with --final. See research/study990.md."""
import json,sys
from collections import Counter
import numpy as np
from . import net990 as n3,collect990 as c3,company969 as co,tiers969 as t9,tiers970 as t0,score972 as s2
from .train962 import ROOT,ro
from .collect969 import company
REPORT=ROOT/"reports/tiers990.json";NAME=(*s2.NAME,"other");CACHE=c3.OUT/"full990.npz"

def score(d):
    """Company scores of the chosen candidate. WildClawBench calibration uses networks without Roller, which shares its tasks."""
    kinds=json.loads(n3.REPORT.read_text(encoding="utf-8"))["chosen"].split(" + ");old=dict(np.load(CACHE)) if CACHE.exists() else {};need=[k for k in d if k not in old or len(old[k])!=len(d[k][1])]
    if need:
        D=n3.Data();new={k:0 for k in need}
        for kind in kinds:
            for f in ("roller","none"):
                use=[k for k in need if (k=="claw")==(f=="roller")]
                if use:
                    s=n3.fit(D,kind,f)
                    for k in use:new[k]=new[k]+s(d[k][1])/len(kinds)
        old|=new;np.savez(CACHE,**old)
    return {k:s2.n7(old[k]) for k in d}

def final_table(ids,r,k):
    y,c,_=t9.truth(ids);V,G=r["version"][k],r["top"][k];ex=r["exact"](k);mk=r["maker"](k)&~ex;out={};lab=ids[:,4]
    for l in sorted(set(lab)):
        q=lab==l;tk=sorted(set(ids[q,2]));ix=np.random.default_rng(973).integers(len(tk),size=(2000,len(tk)));h=np.array([((G==c)&q&(ids[:,2]==t)).sum() for t in tk]);n=np.array([(q&(ids[:,2]==t)).sum() for t in tk])
        out[str(l)]=dict(replies=int(q.sum()),company_top=int((q&(G==c)).sum()),interval=np.quantile(h[ix].sum(1)/n[ix].sum(1),[.025,.975]).round(3).tolist(),version_top=int((q&(V==y)).sum()),exact_right=int((q&ex&(V==y)).sum()),exact_wrong=int((q&ex&(V!=y)).sum()),
            company_right=int((q&mk&(G==c)).sum()),company_wrong=int((q&mk&(G!=c)).sum()),called=[[NAME[a],v] for a,v in Counter(G[q].tolist()).most_common(4)],versions=[[ro.KNOWN[a],v] for a,v in Counter(V[q].tolist()).most_common(3)])
    return out

def main():
    final="--final" in sys.argv;d=s2.sources();from .collect972 import read
    d.update(read())
    if final:d.update(c3.read("final"))
    net=score(d);old=t9.system(d,t0.CALS,"970",.65,co.ART970,True);new=t9.system(d,t0.CALS,"970",.65,co.ART970,True,net=net);out=dict(cuts=new["cuts"],calibration=new["calibration"],tests={})
    if final:assert np.allclose(json.loads(REPORT.read_text(encoding="utf-8"))["cuts"],new["cuts"],atol=1e-6),"changed since freeze"
    for k in d:
        if "cal" in k or k in t0.CALS or k=="openrsi":continue
        out["tests"][k]={n:t9.outcome(d[k][0],r["version"][k],r["top"][k],r["exact"](k),r["maker"](k)) for n,r in (("970",old),("990",new))};print("test |",k,"(now in training)" if k in ("program","roller","trace test") else "")
        for g in out["tests"][k]["990"]:[print("  ",n,g,out["tests"][k][n][g]) for n in ("970","990")]
    if final:
        out["final"]={n:final_table(d["openrsi"][0],r,"openrsi") for n,r in (("970",old),("990",new))}
        for n in out["final"]:print("FINAL",n);[print("   ",a,b) for a,b in out["final"][n].items()]
    REPORT.write_text(json.dumps(out,indent=1),encoding="utf-8",newline="\n")
if __name__=="__main__":main()
