"""Version classifier and three answers with more coding. Embodied First Exam is read only with --final. See research/study970.md."""
import json,sys
from collections import Counter
import numpy as np
from . import score966 as s6,score965 as s5,reject968 as r8,bank969,bank970,company969 as co,tiers969 as t9,encoder970 as e7
from .train962 import K,FAM,ROOT,target,ro
from .collect969 import company
REPORT=ROOT/"reports/tiers970.json";CALS=(*t9.CALS,"claw");EVEN=("lhtb cal","nebcal","tau","claw")
s5.HASH["970"]=s5.s3.ex.RUN/"model970.npz";s5.ENC["970"]=e7.CKPT

def accuracy(data,Z):
    a=s5.exact(data,Z,[s for s in CALS if s not in EVEN])
    for s in EVEN:i=data[s][0];y=np.array([target(b) for b in i[:,4]]);m=y<K;a[s]=s6.balanced(i[m],(Z[s][:,:K].argmax(1)==y)[m])
    return a

def by(ids,r,k,key):
    y,c,_=t9.truth(ids);V,G=r["version"][k],r["top"][k];e=r["exact"](k);m=r["maker"](k)&~e;out={}
    for l in sorted(set(key)):
        q=key==l;out[str(l)]=dict(replies=int(q.sum()),top_exact=int((q&(V==y)).sum()),exact_right=int((q&e&(V==y)).sum()),exact_wrong=int((q&e&(V!=y)).sum()),top_company=int((q&(G==c)).sum()),company_right=int((q&m&(G==c)).sum()),company_wrong=int((q&m&(G!=c)).sum()),
            called=[[ro.KNOWN[a],n] for a,n in Counter(V[q].tolist()).most_common(3)])
    return out

def main():
    final="--final" in sys.argv;data=s6.sets(True);data["maker cal"]=r8.extra("makers","makercal");data.update(bank969.read("cal"));data.update(bank969.read("final"));data["confirm4"]=r8.extra("confirm4","confirm4");data.update(bank970.read("cal"))
    if final:data.update(bank970.read("final","efe"))
    L={t:s5.logits(data,t) for t in ("966","970")};S={"966 mix 0.65":("966",.65),**{f"970 mix {w}":("970",w) for w in (.35,.5,.65)}};acc={}
    for s,(t,w) in S.items():acc[s]=accuracy(data,{k:s5.norm(w*L[t][1][k]+(1-w)*L[t][0][k]) for k in CALS});print(s,{k:round(v,3) for k,v in acc[s].items()},round(np.mean(list(acc[s].values())),4))
    best=max(acc,key=lambda s:np.mean(list(acc[s].values())));print("chosen",best);tag,w=S[best]
    old=t9.system(data);new=t9.system(data,CALS,tag,w,co.ART970,True);was=json.loads(t9.REPORT.read_text(encoding="utf-8"));assert np.allclose(was["cuts"],old["cuts"],atol=1e-6),"969 not reproduced"
    print("company source",new["source"],"cuts",new["cuts"]);[print("cal",s,v) for s,v in new["calibration"].items()]
    out=dict(exact=acc,chosen=best,**{k:new[k] for k in ("company","source","cuts","calibration")},tests={})
    if final:
        p=json.loads(REPORT.read_text(encoding="utf-8"));assert p["chosen"]==best and p["source"]==new["source"] and np.allclose(p["cuts"],new["cuts"],atol=1e-6),"choice changed since freeze"
    for k in data:
        if "cal" in k or k in CALS:continue
        out["tests"][k]={n:t9.outcome(data[k][0],r["version"][k],r["top"][k],r["exact"](k),r["maker"](k)) for n,r in (("969",old),("970",new))}
        print("test |",k,"(now in training)" if k=="program" else "")
        for g in out["tests"][k]["970"]:[print("  ",n,g,out["tests"][k][n][g]) for n in ("969","970")]
    if final:
        i=data["efe"][0];y,c,g=t9.truth(i);suite=i[:,2];u=sorted(set(suite));ix=np.random.default_rng(970).integers(len(u),size=(2000,len(u)));m=g==0;out["efe"]=dict(constant=Counter(y[m].tolist()).most_common(1)[0][1],families=len(u))
        for n,r in (("969",old),("970",new)):
            V,G=r["version"]["efe"],r["top"]["efe"];e=r["exact"]("efe");t={}
            for name,h,q in (("top exact, listed",V==y,m),("top company, listed",G==c,m),("exact answers right, all replies",V==y,e&~np.char.endswith(i[:,4],"undated"))):
                a=np.array([(h&q&(suite==s)).sum() for s in u]);b=np.array([(q&(suite==s)).sum() for s in u]);t[name]=[int(a.sum()),int(b.sum()),*np.quantile(a[ix].sum(1)/b[ix].sum(1),[.025,.975]).round(3).tolist()]
            t["balanced exact"]=s6.balanced(i[m],(V==y)[m]);out["efe"][n]=dict(summary=t,by_model=by(i,r,"efe",i[:,4]),by_harness=by(i,r,"efe",np.array([a+" | "+b for a,b in zip(i[:,3],i[:,4])])))
            print("EFE",n,t);[print("   ",l,v) for l,v in out["efe"][n]["by_harness"].items()]
        print("constant",out["efe"]["constant"],"families",len(u))
    REPORT.write_text(json.dumps(out,indent=1),encoding="utf-8",newline="\n")
if __name__=="__main__":main()
