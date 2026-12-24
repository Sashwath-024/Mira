"""991 against 995, each held set read as it is, curly and straight. --final opens the LinkedIn drafts, --app rescores the exposed app answers. See research/study995.md."""
import json,sys
import numpy as np
from . import net991 as n1,fit995 as f,form995 as f5,score965 as s5,score991 as s1,score992 as s2,score994 as s4,company969 as co,tiers969 as t9,collect994 as c4,collect992 as c2,encoder993 as e3
from .train962 import ROOT
REPORT=ROOT/"reports/tiers995.json";n7=s1.n7;HELD=("prv cal","mix cal",s2.DEV,"lhtb cal","tau","android","held pyrod3v","held gridexis");CACHE=f5.OUT/"cache"

def typed(d,keys):
    """The named sets once more with curly and once more with straight quotes."""
    out={}
    for k in keys:
        for r in ("curly","straight"):ts=[f5.READ[r](t) for t in d[k][2]];out[f"{k} | {r}"]=(d[k][0],f5.bank(f"{k}-{r}","raw",ts).astype(np.float32),ts)
    return out

def formed(d):
    g=f5.FORM[f.form()];return {k:(i,f5.bank("set-"+k.replace(" | ","-"),f.form(),ts).astype(np.float32),[g(t) for t in ts]) for k,(i,_,ts) in d.items()}

def main():
    final="--final" in sys.argv;app="--app" in sys.argv;was=json.loads(REPORT.read_text(encoding="utf-8")) if final or app else None
    if final:assert was["bar"]["met"],"conditions not met, the final stays sealed"
    d=s2.sources();d.update(c4.held());d.update(typed(d,HELD+("SpeechMap",)))
    if final:d["linkedin"]=c4.read("final")["eloquend"]
    if app:d["app"]=c2.read("app")
    N1=n1.predict(d);E1=s1.encoder(d);old=t9.system(d,s1.CALS,"991",.8,co.ART970,True,net={k:n7(.5*N1[k]+.5*E1[k]) for k in d})
    assert np.allclose(old["cuts"],json.loads(s1.REPORT.read_text(encoding="utf-8"))["cuts"],atol=1e-6),"991 not reproduced"
    D=formed(d);keep=s5.OUT;s5.OUT=CACHE;CACHE.mkdir(parents=True,exist_ok=True);s5.HASH["995"]=f.ART;s5.ENC["995"]=f.CKPT
    try:
        N5=f.company(D);E5=s1.encoder(D,"995",f.CKPT,CACHE/"encoder-company.npz");new=t9.system(s2.quiet(D),s2.CALS,"995",.8,co.ART970,True,net={k:n7(.5*N5[k]+.5*E5[k]) for k in D})
    finally:s5.OUT=keep
    S={"991":old,"995":new}
    if was:assert np.allclose(was["cuts"],new["cuts"],atol=1e-6),"cuts changed since freeze"
    out=dict(form=f.form(),cuts=new["cuts"],calibration=new["calibration"],tests={},by={},bar={},extra=was["extra"] if was else {});T=out["tests"]
    for k in d:
        if k in ("app","linkedin") or "cal" in k and k.split(" | ")[0] not in HELD:continue
        T[k]={n:t9.outcome(d[k][0],r["version"][k],r["top"][k],r["exact"](k),r["maker"](k)) for n,r in S.items()};out["by"][k]={n:s1.table(d[k][0],r,k) for n,r in S.items()};print("test |",k)
        for g in T[k]["995"]:[print("  ",n,g,list(T[k][n][g].values())) for n in S]
    from .net990 import recall
    from .collect969 import company as who
    def worst(n,net,k):
        i=d[k][0];y=np.array([who(a) for a in i[:,4]]);m=(y<6)&~((k=="prv cal")&(i[:,4]=="kimi-k3"));return {r:float(np.mean(list(recall(y[m],net[k+x][m]).values()))) for r,x in (("as is",""),("curly"," | curly"),("straight"," | straight"))}
    P={"991":{k:n7(.5*N1[k]+.5*E1[k]) for k in d},"995":{k:n7(.5*N5[k]+.5*E5[k]) for k in d}};out["held"]={n:{k:worst(n,P[n],k) for k in HELD} for n in P}
    for n in P:print("held",n,{k:{a:round(b,2) for a,b in v.items()} for k,v in out["held"][n].items()})
    mean=lambda n,g:float(np.mean([g(v) for v in out["held"][n].values()]));wrong=lambda n:sum(T[k][n]["other company"][a] for k in ("confirm4","new families") for a in ("exact_wrong","company_wrong"));sp=lambda n:T["SpeechMap"][n]["listed"]["top_company"]/T["SpeechMap"][n]["listed"]["replies"]
    out["bar"]=b=dict(as_is={n:mean(n,lambda v:v["as is"]) for n in P},worst={n:mean(n,lambda v:min(v.values())) for n in P},speechmap={n:sp(n) for n in P},outsiders={n:wrong(n) for n in P})
    b["met"]=bool(b["worst"]["995"]>=b["worst"]["991"]+.05 and b["as_is"]["995"]>=b["as_is"]["991"]-.02 and b["speechmap"]["995"]>=b["speechmap"]["991"]-.05 and b["outsiders"]["995"]<=1.1*b["outsiders"]["991"]);print("BAR",b)
    for k in ("app","linkedin"):
        if k in d:
            out["extra"][k]={n:dict(answers=t9.outcome(d[k][0],r["version"][k],r["top"][k],r["exact"](k),r["maker"](k)),by=s1.table(d[k][0],r,k)) for n,r in S.items()}
            for n,v in out["extra"][k].items():print("EXTRA",k,n);[print("  ",a,x) for part in v.values() for a,x in part.items()]
    REPORT.write_text(json.dumps(out,indent=1),encoding="utf-8",newline="\n")
if __name__=="__main__":main()
