"""Study 991 check added after the final: drop prompt groups whose publisher's rows reached training through another upload, then rescore."""
import json
import numpy as np
from . import score991 as s,collect991 as c1,tiers969 as t9,tiers970 as t0,net991 as n1,company969 as co

def overlap():
    """Prompt groups of the final with any answer among the training rows."""
    tidy=lambda t:" ".join(t.split()).lower();have={tidy(r[7]) for r in c1.rows("pool") if r[1]=="train"}
    return {r[2] for r in c1.final() if tidy(r[4]) in have}

def main():
    bad=overlap();d=s.sources();d.update(c1.read("final"));enc=s.encoder(d);net=n1.predict(d);rep=json.loads(s.REPORT.read_text(encoding="utf-8"))
    score={k:s.n7(.5*net[k]+.5*enc[k]) for k in d}
    old=t9.system(d,t0.CALS,"970",.65,co.ART970,True);new=t9.system(d,s.CALS,"991",.8,co.ART970,True,net=score);assert np.allclose(new["cuts"],rep["cuts"],atol=1e-6)
    I=d["alisher"][0];ok=~np.isin(I[:,2],list(bad));out={}
    for n,r in(("970",old),("991",new)):
        a=[v[ok] for v in (r["version"]["alisher"],r["top"]["alisher"],r["exact"]("alisher"),r["maker"]("alisher"))]
        out[n]=t9.outcome(I[ok],*a);print(n,out[n])
        y,c,_=t9.truth(I);V,G=r["version"]["alisher"],r["top"]["alisher"]
        out[n]["by"]={m:dict(replies=int(q.sum()),company_top=int((G[q]==c[q]).sum()),version_top=int((V[q]==y[q]).sum())) for m in sorted(set(I[:,4])) for q in [ok&(I[:,4]==m)]};print(out[n]["by"])
    json.dump(out,open("reports/tiers991-disjoint.json","w",newline="\n"),indent=1)
if __name__=="__main__":main()
