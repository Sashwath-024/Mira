"""Compare the larger encoder with 991 on development data, refit the filter, then score the sealed sets with --app and --essay. See research/study992.md."""
import json,sys
import numpy as np
from . import encoder963 as en,encoder992 as e2,net991 as n1,net990 as n0,score965 as s5,score966 as s6,score991 as s1,company969 as co,tiers969 as t9,tiers970 as t0,collect991 as c1,collect992 as c2,disjoint991 as dj
from .train962 import K,ROOT,target,torch
from .collect969 import company
REPORT=ROOT/"reports/tiers992.json";COM=c2.OUT/"encoder-company.npz";DEV="essay dev";n7=s1.n7
CODING=("lhtb cal","tau","claw","android");EVERY=("prv cal","mix cal",DEV);CHECK=s1.CHECK;CALS=(*s1.CALS,DEV)
MIX={"991 mix 0.8":("991",.8),**{f"992 mix {w}":("992",w) for w in (.5,.65,.8)},"both 0.8":("both",.8)}
for tag in ("992","both"):s5.HASH[tag]=n1.ART;s5.ENC[tag]=None

def encoder(sets):
    """One pass of the larger encoder. The version cache for both encoders is the mean of their log probabilities."""
    path=s5.OUT/"logits-992.npz";V=dict(np.load(path)) if path.exists() else {};C=dict(np.load(COM)) if COM.exists() else {};m=None
    for k,(_,_,ts) in sets.items():
        if k in V and k in C and len(V[k])==len(ts)==len(C[k]):continue
        if m is None:m=e2.Model();m.load_state_dict(torch.load(e2.CKPT,weights_only=True));m=m.cuda().eval()
        seqs=en.tok(ts);jobs=[]
        for i,s in enumerate(seqs):
            q=min(3,max(1,-(-len(s)//en.LEN)));jobs+=[(i,s[a:a+en.LEN]) for a in {int(x) for x in np.linspace(0,max(0,len(s)-en.LEN),q)}]
        jobs.sort(key=lambda j:-len(j[1]));v=np.zeros((len(ts),K+1));c=np.zeros((len(ts),7));n=np.zeros(len(ts))
        with torch.no_grad(),torch.autocast("cuda",dtype=torch.bfloat16):
            for i in range(0,len(jobs),48):
                b=jobs[i:i+48];a,f=m(*en.batch([s for _,s in b]));a=a.float().log_softmax(1).cpu().numpy();f=f.float().log_softmax(1).cpu().numpy()
                for (j,_),p,q in zip(b,a,f):v[j]+=p;c[j]+=q;n[j]+=1
        V[k]=(v/n[:,None]).astype(np.float32);C[k]=(c/n[:,None]).astype(np.float32);print("read",k,len(ts),flush=True);np.savez(path,**V);np.savez(COM,**C)
    one=dict(np.load(s5.OUT/"logits-991.npz"));np.savez(s5.OUT/"logits-both.npz",**{k:(.5*s5.norm(one[k].astype(float))+.5*s5.norm(V[k].astype(float))).astype(np.float32) for k in sets});return {k:n7(C[k]) for k in sets}

def sources():
    d=s1.sources();i,x,ts=c1.read("final")["alisher"];bad=dj.overlap();m=np.array([g not in bad for g in i[:,2]]);d[DEV]=(i[m],x[m],[t for t,k in zip(ts,m) if k]);return d

def quiet(d):
    """Kimi rows of prvsiyan take no part in choices or calibration."""
    i=d["prv cal"][0].copy();i[i[:,4]=="kimi-k3",0]="held";return {**d,"prv cal":(i,*d["prv cal"][1:])}

def choose(d,E1,N,E2):
    L={t:s5.logits(d,t) for t in ("991","992","both")};acc={};use=[c for c in s1.CALS if c!="claw"]
    for n,(t,w) in MIX.items():
        Z={k:s5.norm(w*L[t][1][k]+(1-w)*L[t][0][k]) for k in d};acc[n]=t0.accuracy(d,Z);acc[n].pop("claw")
        for s in EVERY:i=d[s][0];y=np.array([target(b) for b in i[:,4]]);m=(y<K)&(i[:,0]!="held");acc[n][s]=s6.balanced(i[m],(Z[s][:,:K].argmax(1)==y)[m])
        print(n,{k:round(v,3) for k,v in acc[n].items()},round(np.mean(list(acc[n].values())),4))
    C={"991 choice":{k:n7(.5*N[k]+.5*E1[k]) for k in d},"992 encoder":E2,"991 network + 992 encoder":{k:n7(.5*N[k]+.5*E2[k]) for k in d},"all three":{k:n7((N[k]+E1[k]+E2[k])/3) for k in d}};T={}
    for n,z in C.items():
        R={}
        for k in (*CODING,*EVERY,*CHECK):
            i=d[k][0];m=~((k=="prv cal")&(i[:,4]=="kimi-k3"));R[k]=n0.recall(np.array([company(a) for a in i[m,4]]),z[k][m])
        g=lambda ks:float(np.mean([np.mean(list(R[k].values())) for k in ks]));T[n]=dict(score=(g(CODING)+g(EVERY))/2,coding=g(CODING),everyday=g(EVERY),check=g(CHECK),by_source=R)
    ok=[n for n in T if T[n]["check"]>=T["991 choice"]["check"]-.02];best=max(ok,key=lambda n:T[n]["score"]);ver=max(acc,key=lambda n:np.mean(list(acc[n].values())))
    for n,v in T.items():print(f"{n:28s}",*(round(v[k],3) for k in ("score","coding","everyday","check")),"" if n in ok else "(dropped)","<- chosen" if n==best else "")
    for n in ("991 choice",best):[print("  ",n,k,{a:round(b,2) for a,b in v.items()}) for k,v in T[n]["by_source"].items()]
    return acc,ver,T,best,C[best]

def main():
    ask=[w for w in ("app","essay") if f"--{w}" in sys.argv];was=json.loads(REPORT.read_text(encoding="utf-8")) if ask else None
    if "essay" in ask:assert was["bar"]["met"],"bar not met, essay final stays sealed"
    d=sources()
    for w in ask:d[w]=c2.read(w)
    E1=s1.encoder(d);N=n1.predict(d);E2=encoder(d);q=quiet(d);acc,ver,T,comp,score=choose(q,E1,N,E2);tag,w=MIX[ver]
    if ask:assert (was["version"],was["company"])==(ver,comp),"choice changed since freeze"
    S={"970":t9.system(d,t0.CALS,"970",.65,co.ART970,True),"991":t9.system(d,s1.CALS,"991",.8,co.ART970,True,net={k:n7(.5*N[k]+.5*E1[k]) for k in d}),"992":t9.system(q,CALS,tag,w,co.ART970,True,net=score)}
    assert np.allclose(S["991"]["cuts"],json.loads(s1.REPORT.read_text(encoding="utf-8"))["cuts"],atol=1e-6),"991 not reproduced"
    if ask:assert np.allclose(was["cuts"],S["992"]["cuts"],atol=1e-6),"cuts changed since freeze"
    out=dict(version=ver,company=comp,version_scores=acc,company_scores=T,cuts=S["992"]["cuts"],calibration=S["992"]["calibration"],tests={},final=was.get("final",{}) if was else {})
    for k in d:
        if k in ask or "cal" in k and k not in EVERY or k in t0.CALS:continue
        out["tests"][k]={n:t9.outcome(d[k][0],r["version"][k],r["top"][k],r["exact"](k),r["maker"](k)) for n,r in S.items()};print("test |",k,"(in calibration)" if k in EVERY else "")
        for g in out["tests"][k]["992"]:[print("  ",n,g,list(out["tests"][k][n][g].values())) for n in S]
    wrong=lambda n:sum(out["tests"][k][n]["other company"][a] for k in ("confirm4","new families") for a in ("exact_wrong","company_wrong"));av=lambda n:float(np.mean(list(acc[n].values())))
    out["bar"]=b=dict(everyday_company_gain=T[comp]["everyday"]-T["991 choice"]["everyday"],version_gain=av(ver)-av("991 mix 0.8"),outsiders_named={n:wrong(n) for n in ("991","992")});b["met"]=bool((b["everyday_company_gain"]>=.05 or b["version_gain"]>=.05) and wrong("992")<=wrong("991"));print("BAR",b)
    for f in ask:
        out["final"][f]={n:dict(answers=t9.outcome(d[f][0],r["version"][f],r["top"][f],r["exact"](f),r["maker"](f)),by=s1.table(d[f][0],r,f)) for n,r in S.items()}
        for n,v in out["final"][f].items():print("FINAL",f,n);[print("  ",a,b) for a,b in v["answers"].items()];[print("     ",a,b) for a,b in v["by"].items()]
    REPORT.write_text(json.dumps(out,indent=1),encoding="utf-8",newline="\n")
if __name__=="__main__":main()
