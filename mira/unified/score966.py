"""Choose and test the study 966 system. Pareto Rail is read only with --final, after the choice is committed."""
import json,sys
import numpy as np
from . import score965 as s5,encoder966 as e6
from .bank966 import read,texts
from .train962 import K,ROOT,target,net,ro
from .score962 import frozen
REPORT=ROOT/"reports/score966.json"
s5.HASH["966"]=s5.s3.ex.RUN/"model966.npz";s5.ENC["966"]=e6.CKPT
CALS=("speech cal","bench cal","team cal","trace cal","lhtb cal")

def balanced(ids,hit):
    y=ids[:,4];return float(np.mean([hit[y==m].mean() for m in sorted(set(y))]))

def sets(final=False):
    data=s5.sets(True);ids,x=read();text={r[5]:r[7] for r in texts()};whole=ids[:,6]!="part"
    for k,m in {"lhtb cal":ids[:,1]=="cal","held coding":(ids[:,1]=="train")&(ids[:,0]=="held"),**({"pareto":ids[:,1]=="final"} if final else {})}.items():
        m=m&whole;data[k]=ids[m],x[m].astype(np.float32),[text[a] for a in ids[m,5]]
    return data

def main():
    final="--final" in sys.argv;data=sets(final);L={t:s5.logits(data,t) for t in ("965","966")}
    S={"965 mix 0.65":("965",.65),"hash 966":("966",0.),"encoder 966":("966",1.),**{f"966 mix {w}":("966",w) for w in (.35,.5,.65)}}
    Z={s:{k:s5.norm(w*L[t][1][k]+(1-w)*L[t][0][k]) for k in data} for s,(t,w) in S.items()};cal={}
    for s,z in Z.items():
        cal[s]=s5.exact(data,z,CALS);i=data["lhtb cal"][0];y=np.array([target(a) for a in i[:,4]]);m=y<K
        cal[s]["lhtb cal"]=balanced(i[m],(z["lhtb cal"][:,:K].argmax(1)==y)[m]);print(s,{k:round(v,3) for k,v in cal[s].items()},round(np.mean(list(cal[s].values())),4))
    best=max(cal,key=lambda s:np.mean(list(cal[s].values())));out=dict(calibration=cal,chosen=best,rules={},tests={})
    if final:assert json.loads(REPORT.read_text(encoding="utf-8"))["chosen"]==best,"choice changed since freeze"
    for tag,s,src in (("965","965 mix 0.65",CALS[:4]),("chosen",best,CALS)):
        t=S[s][0];accept,name,table=s5.rule(data,*L[t],Z[s],src);out["rules"][tag]=dict(system=s,rule=name,calibration=table[name]);print(tag,s,name,json.dumps(table[name]))
        out["tests"][tag]={}
        for k in data:
            if "cal" in k and k!="lhtb cal":continue
            v=s5.test(data[k][0],Z[s][k],accept(k));i=data[k][0];y=np.array([target(a) for a in i[:,4]]);m=y<K
            if m.any():v["balanced"]=balanced(i[m],(Z[s][k][:,:K].argmax(1)==y)[m])
            out["tests"][tag][k]=v;print(tag,"|",k,{a:b for a,b in v.items() if a!="by" or k in ("lhtb cal","pareto","trace test","trace final")})
    if final:
        i,x,_=data["pareto"];y=np.array([target(a) for a in i[:,4]]);m=np.isin(y,[ro.KNOWN.index(a) for a in net.TARGETS]);a,b=frozen(x[m])
        out["older"]={n:dict(correct=int((p==y[m]).sum()),shared=int(m.sum()),balanced=balanced(i[m],p==y[m])) for n,p in (("954",a),("960",b))};print("older",out["older"])
    REPORT.write_text(json.dumps(out,indent=1),encoding="utf-8",newline="\n")
if __name__=="__main__":main()
