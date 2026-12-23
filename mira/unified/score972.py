"""Choose the company score by source holdout, refit the filter, then score the final once with --final."""
import json,sys
from collections import Counter
import numpy as np
from . import score966 as s6,score965 as s5,reject968 as r8,bank966,bank969,bank970,company969 as co,tiers969 as t9,tiers970 as t0,encoder972 as e
from .train962 import ROOT,K,ro
from .collect969 import company
CODE=ROOT/"reports/company972.json";REPORT=ROOT/"reports/tiers972.json";NET=lambda f:co.t.ex.RUN/f"company972-{f}.npz";NAME=("GPT","Claude","Gemini","Kimi","Qwen","DeepSeek")
HOLD={"A":("longtail","program","trace cal","claw","lhtb cal","tau"),"B":("team cal","nebcal","dogma")};SKIP={"A":("longtail","program","trace"),"B":("team_train","nebius","dogma")}
n7=lambda a:a-np.logaddexp.reduce(a,1,keepdims=True)

def blend(net,enc,w,b):
    z=w*enc+(1-w)*net;z=z.copy();z[:,3:6]+=b;return n7(z)

def recall(ids,z):
    g=np.array([company(m) for m in ids[:,4]]);v=z[:,:6].argmax(1);return {NAME[c]:float((v==c)[g==c].mean()) for c in range(6) if (g==c).sum()>=5}

def sources():
    d=s6.sets(True);d["maker cal"]=r8.extra("makers","makercal");d.update(bank969.read("cal"));d.update(bank969.read("final"));d["confirm4"]=r8.extra("confirm4","confirm4");d.update(bank970.read("cal"));return d

def choose():
    d=sources();d["longtail"]=bank970.read("train")["longtail"];ids,x=bank966.read();ts=[r[7] for r in bank966.texts()];m=(ids[:,3]=="dogma")&(ids[:,1]=="train")&(ids[:,0]!="held");d["dogma"]=(ids[m],x[m].astype(np.float32),[t for t,q in zip(ts,m) if q])
    N={};E={}
    for f in "AB":
        q={k:d[k] for k in (*HOLD[f],*(("speech cal","bench cal") if f=="A" else ()))};N.update(co.predict(q,NET(f)));E.update(e.predict(q,f))
    use=[k for f in "AB" for k in HOLD[f]];T={}
    for n,w in (("network",0.),("encoder",1.),("average 0.35",.35),("average 0.5",.5),("average 0.65",.65)):
        for b in (0,.5,1,1.5,2):
            R={k:recall(d[k][0],blend(N[k],E[k],w,b)) for k in N};big=np.mean([R[k][c] for k in use for c in NAME[:3] if c in R[k]]);small=np.mean([R[k][c] for k in use for c in NAME[3:] if c in R[k]])
            T[f"{n} +{b}"]=dict(weight=w,add=b,mean=float(np.mean([np.mean(list(R[k].values())) for k in use])),first_three=float(big),other_three=float(small),by_source=R)
    base=T["network +0"]["first_three"];ok={n:v for n,v in T.items() if v["first_three"]>=base-.05};best=max(ok,key=lambda n:ok[n]["mean"])
    for n,v in T.items():print(n,"mean",round(v["mean"],3),"GPT/Claude/Gemini",round(v["first_three"],3),"Kimi/Qwen/DeepSeek",round(v["other_three"],3),"" if n in ok else "(dropped)","<- chosen" if n==best else "")
    for n in ("network +0",best):[print("  ",n,k,{c:round(a,2) for c,a in v.items()}) for k,v in T[n]["by_source"].items()]
    CODE.write_text(json.dumps(dict(chosen=best,candidates=T),indent=1),encoding="utf-8",newline="\n")

def final_table(d,r,k):
    i=d[k][0];y,c,_=t9.truth(i);V,G=r["version"][k],r["top"][k];ex=r["exact"](k);mk=r["maker"](k)&~ex;out={}
    for l in sorted({(a,b) for a,b in zip(i[:,3],i[:,4])}|{("all",b) for b in i[:,4]}):
        q=(i[:,4]==l[1])&((i[:,3]==l[0])|(l[0]=="all"));tk=sorted(set(i[q,2]));ix=np.random.default_rng(972).integers(len(tk),size=(2000,len(tk)));h=np.array([((G==c)&q&(i[:,2]==t)).sum() for t in tk]);n=np.array([(q&(i[:,2]==t)).sum() for t in tk])
        out[" | ".join(l)]=dict(replies=int(q.sum()),company_top=int((q&(G==c)).sum()),interval=np.quantile(h[ix].sum(1)/n[ix].sum(1),[.025,.975]).round(3).tolist(),version_top=int((q&(V==y)).sum()),exact_right=int((q&ex&(V==y)).sum()),exact_wrong=int((q&ex&(V!=y)).sum()),company_right=int((q&mk&(G==c)).sum()),company_wrong=int((q&mk&(G!=c)).sum()),called=[[NAME[a],v] for a,v in Counter(G[q].tolist()).most_common(3)])
    return out

def main():
    final="--final" in sys.argv;C=json.loads(CODE.read_text(encoding="utf-8"));v=C["candidates"][C["chosen"]];d=sources()
    if final:
        from .collect972 import read
        d.update(read())
    N=co.predict(d,co.ART970);E=e.predict(d,"full") if v["weight"] else N;net={k:blend(N[k],E[k],v["weight"],v["add"]) for k in d}
    old=t9.system(d,t0.CALS,"970",.65,co.ART970,True);new=t9.system(d,t0.CALS,"970",.65,co.ART970,True,net=net);out=dict(company=C["chosen"],cuts=new["cuts"],calibration=new["calibration"],tests={})
    if final:assert np.allclose(json.loads(REPORT.read_text(encoding="utf-8"))["cuts"],new["cuts"],atol=1e-6),"changed since freeze"
    for k in d:
        if "cal" in k or k in t0.CALS:continue
        out["tests"][k]={n:t9.outcome(d[k][0],r["version"][k],r["top"][k],r["exact"](k),r["maker"](k)) for n,r in (("970",old),("972",new))};print("test |",k)
        for g in out["tests"][k]["972"]:[print("  ",n,g,out["tests"][k][n][g]) for n in ("970","972")]
    if final:
        out["final"]={k:{n:final_table(d,r,k) for n,r in (("970",old),("972",new))} for k in ("roller","android")}
        for k in out["final"]:
            for n in ("970","972"):print("FINAL",k,n);[print("   ",a,b) for a,b in out["final"][k][n].items()]
    REPORT.write_text(json.dumps(out,indent=1),encoding="utf-8",newline="\n")
if __name__=="__main__":
    if "--nets" in sys.argv:
        for f in "AB":co.main(SKIP[f],NET(f))
    elif "--choose" in sys.argv:choose()
    else:main()
