"""Bring texts to one typed form and choose the form on held publishers. See research/study995.md."""
import json,re,sys
from multiprocessing import Pool
import numpy as np
from .plain993 import plain
from .collect963 import job
from .train962 import K,ROOT,ro
from .collect969 import company
OUT=ROOT/"data/form995";REPORT=ROOT/"reports/form995.json";FORMS=("raw","quotes","marks","flat")
SAME=str.maketrans({"‘":"'","’":"'","‚":"'","‛":"'","′":"'","“":'"',"”":'"',"„":'"',"‟":'"',"″":'"',"\u00a0":" ","\u202f":" ","\u2009":" ","\u200a":" ","\u2007":" ","\u2011":"-","\u2010":"-","\u200b":None,"\u200c":None,"\u200d":None,"\ufeff":None,"\u2060":None,"…":"..."})
def quotes(t):return t.translate(SAME)
def marks(t):
    q=plain(quotes(t));return q or quotes(t)
def flat(t):return " ".join(marks(t).split())
def curly(t):
    """What a page's smart quotes do to plain typing."""
    t=re.sub(r"(^|[\s(\[—–])\"",r"\1“",t,flags=re.M).replace('"',"”");return re.sub(r"(^|[\s(\[—–“])'",r"\1‘",t,flags=re.M).replace("'","’")
FORM={"raw":lambda t:t,"quotes":quotes,"marks":marks,"flat":flat}

def _one(a):
    form,ts=a;return job([FORM[form](t) for t in ts])
def bank(name,form,ts):
    """Hashed features of texts in one form, kept on disk."""
    OUT.mkdir(parents=True,exist_ok=True);p=OUT/f"{name}-{form}.npy".replace(" ","-")
    if p.exists():
        x=np.load(p)
        if len(x)==len(ts):return x
    with Pool(8) as q:x=np.vstack(q.map(_one,[(form,ts[i:i+256]) for i in range(0,len(ts),256)])).astype(np.float16)
    np.save(p,x);return x

def rows():
    """The encoder rows of 994: text, version, source, release and company (-1 when unknown)."""
    from . import encoder994 as e4
    R,w,c=e4.data();return R,w,c

class Data:
    """What net990.fit needs, for one form."""
    def __init__(s,form,R,c,name="training"):
        from .train962 import torch,DEV
        x=bank(name,form,[r[0] for r in R]);m=c>=0;s.X=torch.from_numpy(x[m]).to(DEV);s.y=c[m]
        s.rel=np.array([ro.KNOWN[r[1]] if 0<=r[1]<K else str(r[3]).lower().split("/")[-1] for r,k in zip(R,m) if k]);s.src=np.array([r[2].split(":")[0] for r,k in zip(R,m) if k])

def held():
    """Sets no training row comes from. Kimi rows of prvsiyan are left out, since that label failed its check in 991."""
    from . import score992 as s2,collect994 as c4
    d=s2.sources();h=c4.held();d={**{k:d[k] for k in ("prv cal","mix cal","essay dev","lhtb cal","tau","android")},**{k:h[k] for k in ("held pyrod3v","held gridexis")}};out={}
    for k,(i,_,ts) in d.items():
        c=np.array([company(a) for a in i[:,4]]);m=(c<6)&~((k=="prv cal")&(i[:,4]=="kimi-k3"));out[k]=(c[m],[t for t,q in zip(ts,m) if q])
    return out
READ={"as is":lambda t:t,"curly":curly,"straight":quotes}

def main():
    from . import net990 as n0
    R,_,c=rows();H=held();out={}
    for form in FORMS:
        s=n0.fit(Data(form,R,c),"more","none");T={}
        for k,(y,ts) in H.items():
            for r,f in READ.items():
                z=s(bank(f"{k}-{r}",form,[f(t) for t in ts]).astype(np.float32));T.setdefault(k,{})[r]=n0.recall(y,z)
        mean={k:{r:float(np.mean(list(v.values()))) for r,v in a.items()} for k,a in T.items()};out[form]=dict(score=float(np.mean([min(a.values()) for a in mean.values()])),as_is=float(np.mean([a["as is"] for a in mean.values()])),mean=mean,recall=T)
        print(form,"worst",round(out[form]["score"],3),"as is",round(out[form]["as_is"],3),{k:{r:round(v,2) for r,v in a.items()} for k,a in mean.items()},flush=True)
    best=max(FORMS,key=lambda f:out[f]["score"]);print("chosen",best);REPORT.write_text(json.dumps(dict(chosen=best,forms=out),indent=1),encoding="utf-8",newline="\n")
if __name__=="__main__":main()
