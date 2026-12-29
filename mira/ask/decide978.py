"""Ask mode, fourth version: 977 decides whether and which company, then a comparison inside that company picks the version.

    python -m mira.ask.decide978 check pool977.npz    cross-validated results of 977 and 978
    python -m mira.ask.decide978 name  lists.txt      one list per line
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
import json,re,sys,zlib
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from . import decide975 as d,decide977 as t,screen973 as q
from .pool977 import features

MODEL=Path(__file__).parent/"page/model.json"
LONG=400              # the question asks for 300 numbers; a reply with more than this many ignored it
GAPS={1:6,2:4,3:4}     # versions this close to the best one share a short list

def fit(X,y):
    """Linear scores among one company's listed versions, using only how their own lists vary."""
    names=np.array(sorted(set(y)));sd=X.std(0)+1e-6;Z=X/sd;M=np.array([Z[y==c].mean(0) for c in names]);r=Z-M[np.searchsorted(names,y)];S=r.T@r/len(Z);p=len(S)
    W=np.linalg.solve(.5*S+.5*np.trace(S)/p*np.eye(p),M.T);return names,W/sd[:,None],-.5*(M.T*W).sum(0)

def within(X,y):return {c:fit(X[u],y[u]) for c in sorted(q.OURS) for u in [np.array([a in d.LISTED and q.company(a)==c for a in y])]}

def narrow(m,scores,gap,wide={}):
    """Replace 977's close versions by the ones the company's own comparison cannot separate."""
    c={q.company(a) for a in m["close"]}
    if len(c)!=1:return m
    f=c.pop();gap=max(gap,wide.get(f,0));names,z=scores[f];return dict(m,close=[str(names[i]) for i in np.argsort(-z) if z.max()-z[i]<gap])

def work(job):
    source,e,g=job;D=d.D;m=D["model"];kind=np.array([d.who(a) for a in m]);fold=np.array([zlib.crc32(a.encode())%6 for a in D["env"]])
    out=np.isin(kind,["older","other company"]);away=out&np.array([q.fold(a if q.company(a) in q.OURS else q.company(a))==g for a in m])
    te=np.flatnonzero((D["source"]==source)&(fold==e)&(away|~out));tr=(fold!=e)&~away
    if source in ("held","old"):tr&=D["source"]!=source
    if not len(te):return []
    names,W,b,table=d.fit(D["X"][tr],m[tr],D["effort"][tr]);F=within(D["X"][tr],m[tr]);r=[]
    for k in (1,2,3):
        for key,ix in d.groups(te,k):x=D["X"][ix].mean(0);v=d.measure(names,x@W+b,table);r.append((k,key[0],key[1],v,narrow(v,{c:(n,x@w+a) for c,(n,w,a) in F.items()},GAPS[k])))
    return r

def check(path,out_file="reports/check978.json",cutfile=None):
    with ProcessPoolExecutor(4,initializer=d.init,initargs=(path,)) as p:R=[r for v in p.map(work,[(s,e,g) for s in t.OLD+t.NEW if s!="res" for e in range(6) for g in range(4)]) for r in v]
    out={}
    for k,a in d.AIMS.items():
        for tag,i in (("977",3),("978",4)):
            B=[(r[1],r[2],r[i]) for r in R if r[0]==k];c=d.choose(B,a);by={}
            for _,m,v in B:
                if d.who(m)=="listed":x,l=d.answer(v,c["name"],c["company"]);by.setdefault(q.company(m),Counter())[x if x in ("unknown","random") else x+(" right" if d.right(x,l,m) else " wrong")]+=1
            out[f"{k} {tag}"]=dict(c,by_company={f:dict(sorted(v.items())) for f,v in sorted(by.items())})
    json.dump(out,open(out_file,"w"),indent=1)
    if cutfile:cutfile.write_text(json.dumps({k:{a:out[f"{k} 978"][a] for a in ("name","company")} for k in d.AIMS},indent=1)+"\n")
    for k,v in out.items():print(k,v["name"],v["company"],v["balanced_percent"])

def table_of(names,W,b):return dict(models=names.tolist(),bias=np.round(b,3).tolist(),weights=np.round(W,2).tolist())

def build(path,cutfile=t.CUTS):
    d.init(path);D=d.D;names,W,b,table=d.fit(D["X"],D["model"],D["effort"]);cuts={k:dict(name=c["name"],company=c["company"],gap=GAPS[int(k)]) for k,c in json.loads(cutfile.read_text()).items()}
    MODEL.write_text(json.dumps(dict(source="Dubias (567fb2bf8c38), ModelTrace (9dfc8ae9e6a1) and Chanshui (114d197), all MIT",**table_of(names,W,b),table=np.round(table,1).tolist(),
        within={c:table_of(*v) for c,v in within(D["X"],D["model"]).items()},cuts=cuts,listed=sorted(d.LISTED),rule=dict(gap=d.GAP,ratio=d.RATIO,spread=d.SPREAD,random=d.RANDOM,most=d.MOST)),separators=(",",":")))
    print(MODEL.stat().st_size,"bytes",len(names),"models",W.shape[0],"measurements")

def tidy(text):
    """Remove what chat apps and AIs put around the numbers: line numbers, row labels, headings, a few numbers out of range."""
    lines=[re.sub(r"^[^0-9A-Za-z]*[0-9]+\s*[-\u2013]\s*[0-9]+\s*[^0-9A-Za-z,;.]*:[^0-9A-Za-z]*","",l) for l in re.split(r"\r?\n",text)]
    of=lambda l:re.findall("[0-9]+",l);full=[of(l) for l in lines if of(l)]
    if len(full)>=20 and all(len(v)>1 and int(v[0])==int(full[0][0])+i for i,v in enumerate(full)):lines=[re.sub("[0-9]+","",l,count=1) for l in lines]
    body="\n".join(l for l in lines if not (re.search("[A-Za-z]",l) and len(of(l))<4));bad=lambda v:not 1<=int(v)<=q.TOP;every=of(body)
    return re.sub("[0-9]+",lambda m:"" if bad(m[0]) else m[0],body) if sum(map(bad,every))<=.05*len(every) else body

def long(text):
    """How many numbers a reply holds if it is far too long to trust, else 0. Counts the whole reply, not only the part that is scored."""
    n=len(re.findall("[0-9]+",tidy(text)));return n if n>LONG else 0

def name(texts):
    p=json.loads(MODEL.read_text());lists=[a for a in (q.numbers(tidy(t))[:300] for t in texts) if len(a)>=165]
    if not lists:return "too short",[],{}
    x=np.mean([features(a) for a in lists],0);s=lambda v:x@np.array(v["weights"])+v["bias"];c=p["cuts"][str(min(len(lists),3))]
    m=narrow(d.measure(np.array(p["models"]),s(p),np.array(p["table"])),{f:(np.array(v["models"]),s(v)) for f,v in p["within"].items()},c["gap"],p.get("wide",{}))
    return *d.answer(m,c["name"],c["company"]),m

if __name__=="__main__":
    if sys.argv[1]=="name":
        with open(sys.argv[2],encoding="utf-8") as f:lists=[l for l in f if l.strip() and l[0]!="#"]
        for i,l in enumerate(lists,1):
            if n:=long(l):print(f"Warning: reply {i} has {n} numbers, but the question asks for 300. It ignored the question, so don't trust an answer that uses it.",file=sys.stderr)
        print(*name(lists))
    else:check(sys.argv[2])
