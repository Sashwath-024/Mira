"""Compare 991 and 993 on replies with and without formatting marks, then rescore the exposed app answers with --app. See research/study993.md."""
import json,sys
import numpy as np
from . import net991 as n1,net993 as n3,net990 as n0,encoder993 as e3,score965 as s5,score966 as s6,score991 as s1,score992 as s2,company969 as co,tiers969 as t9,tiers970 as t0,collect992 as c2,plain993 as pl
from .train962 import K,ROOT,target
from .collect969 import company
REPORT=ROOT/"reports/tiers993.json";n7=s1.n7;PS,PB="plain speech all","plain bench cal";PLAIN=(PS,PB);CALS=(*s2.CALS,*PLAIN)
MIX={f"{t} mix {w}":(t,w) for t in ("991","993") for w in (.5,.65,.8)};s5.HASH["993"]=n3.ART;s5.ENC["993"]=e3.CKPT

def sources():
    d=s2.sources();P=pl.copies(d,["speech cal","speech cal none","maker cal","bench cal","SpeechMap","new families"]);a=[P["plain "+k] for k in ("speech cal","speech cal none","maker cal")]
    d[PS]=(np.concatenate([v[0] for v in a]),np.concatenate([v[1] for v in a]),sum([v[2] for v in a],[]));d.update({k:P[k] for k in (PB,"plain SpeechMap","plain new families")});return d

def choose(d,N,E):
    L={t:s5.logits(d,t) for t in ("991","993")};acc={}
    for n,(t,w) in MIX.items():
        Z={k:s5.norm(w*L[t][1][k]+(1-w)*L[t][0][k]) for k in d};acc[n]=t0.accuracy(d,Z);acc[n].pop("claw",None)
        for s in (*s2.EVERY,*PLAIN):i=d[s][0];y=np.array([target(b) for b in i[:,4]]);m=(y<K)&(i[:,0]!="held");acc[n][s]=s6.balanced(i[m],(Z[s][:,:K].argmax(1)==y)[m])
        print(n,{k:round(v,3) for k,v in acc[n].items()},round(np.mean(list(acc[n].values())),4))
    mean=lambda n:np.mean(list(acc[n].values()));check=lambda n:np.mean([acc[n][k] for k in s1.CHECK]);C={}
    for t in N:C|={f"{t} network":N[t],f"{t} encoder":E[t],f"{t} average":{k:n7(.5*N[t][k]+.5*E[t][k]) for k in d}}
    T={}
    for n,z in C.items():
        R={}
        for k in (*s2.CODING,*s2.EVERY,*PLAIN,*s1.CHECK):
            i=d[k][0];m=~((k=="prv cal")&(i[:,4]=="kimi-k3"))&((k!=PS)|np.array([target(a)<K for a in i[:,4]]));R[k]=n0.recall(np.array([company(a) for a in i[m,4]]),z[k][m])
        g=lambda ks:float(np.mean([np.mean(list(R[k].values())) for k in ks]));T[n]=dict(coding=g(s2.CODING),everyday=g(s2.EVERY),plain=g(PLAIN),check=g(s1.CHECK),by_source=R);T[n]["score"]=(T[n]["coding"]+T[n]["everyday"]+T[n]["plain"])/3
    ver=max((n for n in MIX if check(n)>=check("991 mix 0.8")-.02),key=mean);ok=[n for n in T if T[n]["check"]>=T["991 average"]["check"]-.02];best=max(ok,key=lambda n:T[n]["score"])
    for n,v in T.items():print(f"{n:14s}",*(round(v[k],3) for k in ("score","coding","everyday","plain","check")),"" if n in ok else "(dropped)","<- chosen" if n==best else "")
    print("version",ver);[print("  ",n,k,{a:round(b,2) for a,b in v.items()}) for n in ("991 average",best) for k,v in T[n]["by_source"].items()];return acc,ver,T,best,C

def main():
    app="--app" in sys.argv;was=json.loads(REPORT.read_text(encoding="utf-8")) if app else None;d=sources()
    if app:d["app"]=c2.read("app")
    N={"991":n1.predict(d),"993":n3.predict(d)};E={"991":s1.encoder(d),"993":s1.encoder(d,"993",e3.CKPT,pl.OUT/"encoder-company.npz")};q=s2.quiet(d);acc,ver,T,comp,C=choose(q,N,E);tag,w=MIX[ver]
    if app:assert (was["version"],was["company"])==(ver,comp),"choice changed since freeze"
    S={"991":t9.system(d,s1.CALS,"991",.8,co.ART970,True,net=C["991 average"]),"993":t9.system(q,CALS,tag,w,co.ART970,True,net=C[comp])}
    assert np.allclose(S["991"]["cuts"],json.loads(s1.REPORT.read_text(encoding="utf-8"))["cuts"],atol=1e-6),"991 not reproduced"
    if app:assert np.allclose(was["cuts"],S["993"]["cuts"],atol=1e-6),"cuts changed since freeze"
    out=dict(version=ver,company=comp,version_scores=acc,company_scores=T,cuts=S["993"]["cuts"],calibration=S["993"]["calibration"],tests={},app={})
    for k in d:
        if k=="app" or k in CALS or k in ("maker cal","speech cal none"):continue
        out["tests"][k]={n:t9.outcome(d[k][0],r["version"][k],r["top"][k],r["exact"](k),r["maker"](k)) for n,r in S.items()};print("test |",k)
        for g in out["tests"][k]["993"]:[print("  ",n,g,list(out["tests"][k][n][g].values())) for n in S]
    t=out["tests"];gain=lambda k,a:(t[k]["993"]["listed"][a]-t[k]["991"]["listed"][a])/t[k]["991"]["listed"]["replies"];wrong=lambda n:sum(t[k][n]["other company"][a] for k in ("confirm4","new families","plain new families") for a in ("exact_wrong","company_wrong"))
    out["bar"]=b=dict(plain_version=gain("plain SpeechMap","top_exact"),plain_company=gain("plain SpeechMap","top_company"),version=gain("SpeechMap","top_exact"),company=gain("SpeechMap","top_company"),outsiders={n:wrong(n) for n in S});b["met"]=bool(max(b["plain_version"],b["plain_company"])>=.05 and min(b["version"],b["company"])>=-.02 and wrong("993")<=1.1*wrong("991"));print("BAR",b)
    if app:
        out["app"]={n:dict(answers=t9.outcome(d["app"][0],r["version"]["app"],r["top"]["app"],r["exact"]("app"),r["maker"]("app")),by=s1.table(d["app"][0],r,"app")) for n,r in S.items()}
        for n,v in out["app"].items():print("APP",n);[print("  ",a,x) for part in v.values() for a,x in part.items()]
    REPORT.write_text(json.dumps(out,indent=1),encoding="utf-8",newline="\n")
if __name__=="__main__":main()
