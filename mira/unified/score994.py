"""991 against 994 on held chats and older tests. The LinkedIn final is read with --final, and only if the other conditions hold. See research/study994.md."""
import json,sys
import numpy as np
from . import net991 as n1,net994 as n4,encoder994 as e4,score965 as s5,score991 as s1,score992 as s2,company969 as co,tiers969 as t9,collect994 as c4,plain993 as pl
from .train962 import ROOT
REPORT=ROOT/"reports/tiers994.json";n7=s1.n7;CHATS=("held jackrong","held luvette","held pyrod3v","held dolci","held gridexis")
s5.HASH["994"]=n4.ART;s5.ENC["994"]=e4.CKPT

def main():
    final="--final" in sys.argv;was=json.loads(REPORT.read_text(encoding="utf-8")) if final else None
    if final:assert was["bar"]["met"],"conditions not met, the final stays sealed"
    d=s2.sources();d.update(c4.held());d.update(pl.copies(d,["SpeechMap"]))
    if final:d["linkedin"]=c4.read("final")["eloquend"]
    N={"991":n1.predict(d),"994":n4.predict(d)};E={"991":s1.encoder(d),"994":s1.encoder(d,"994",e4.CKPT,c4.OUT/"encoder-company.npz")};C={t:{k:n7(.5*N[t][k]+.5*E[t][k]) for k in d} for t in N};q=s2.quiet(d)
    S={"991":t9.system(d,s1.CALS,"991",.8,co.ART970,True,net=C["991"]),"994":t9.system(q,s2.CALS,"994",.8,co.ART970,True,net=C["994"])}
    assert np.allclose(S["991"]["cuts"],json.loads(s1.REPORT.read_text(encoding="utf-8"))["cuts"],atol=1e-6),"991 not reproduced"
    if final:assert np.allclose(was["cuts"],S["994"]["cuts"],atol=1e-6),"cuts changed since freeze"
    out=dict(cuts=S["994"]["cuts"],calibration=S["994"]["calibration"],tests={},by={},final={});t=out["tests"]
    for k in d:
        if k=="linkedin" or "cal" in k and k not in s2.EVERY:continue
        t[k]={n:t9.outcome(d[k][0],r["version"][k],r["top"][k],r["exact"](k),r["maker"](k)) for n,r in S.items()};print("test |",k,"(in calibration)" if k in s2.CALS else "")
        for g in t[k]["994"]:[print("  ",n,g,list(t[k][n][g].values())) for n in S]
        if k in (*CHATS,s2.DEV):
            out["by"][k]={n:s1.table(d[k][0],r,k) for n,r in S.items()}
            for n in S:[print("     ",n,a,{b:v[b] for b in ("replies","company_top","version_top","called")}) for a,v in out["by"][k][n].items()]
    top=lambda k,n:sum(v["top_company"] for g,v in t[k][n].items() if g!="other company")/sum(v["replies"] for g,v in t[k][n].items() if g!="other company");gain=lambda k:top(k,"994")-top(k,"991");wrong=lambda n:sum(t[k][n]["other company"][a] for k in ("confirm4","new families") for a in ("exact_wrong","company_wrong"))
    out["bar"]=b={k:gain(k) for k in (*CHATS,"SpeechMap","plain SpeechMap")}|dict(outsiders={n:wrong(n) for n in S});b["met"]=bool(b["held pyrod3v"]>=.1 and b["SpeechMap"]>=-.02 and min(b["held dolci"],b["held gridexis"])>=-.05 and wrong("994")<=1.1*wrong("991"));print("BAR",b)
    if final:
        out["final"]={n:dict(answers=t9.outcome(d["linkedin"][0],r["version"]["linkedin"],r["top"]["linkedin"],r["exact"]("linkedin"),r["maker"]("linkedin")),by=s1.table(d["linkedin"][0],r,"linkedin")) for n,r in S.items()}
        for n,v in out["final"].items():print("FINAL",n);[print("  ",a,x) for part in v.values() for a,x in part.items()]
    REPORT.write_text(json.dumps(out,indent=1),encoding="utf-8",newline="\n")
if __name__=="__main__":main()
