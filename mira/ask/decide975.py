"""Ask mode, second version: exact version, short list, company, computer-made or unknown.

    python -m mira.ask.decide975 tune  pool.npz     choose and store the cut-offs (cross-validated)
    python -m mira.ask.decide975 build pool.npz     fit on every development list
    python -m mira.ask.decide975 page               write the browser copy's data
    python -m mira.ask.decide975 name  lists.txt    one list per line

Changes from decide.py: the shared effect of thinking harder is ignored, computer-made lists are classes of
their own, and a match must fit the way real lists of that model relate to every other model.
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
import json,sys,zlib
from collections import Counter,defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from . import screen973 as q
from .decide import LISTED,MOST,right

HERE=Path(__file__).parent;CUTS=HERE/"cuts975.json";MODEL=HERE/"model975.json"
SHRINK=.5;SHIFT=.2          # covariance shrinkage; weight of the thinking directions that are ignored
GAP=4;RATIO=.3;SPREAD=6     # short list: score gap, share of the usual gap; penalty for an odd pattern
RANDOM=3                    # lead a random class needs before the answer is "random"
SHIFTED=("gpt-6-astra","gpt-6.2-astra","gpt-6.2-sol","gpt-6.3-astra")

def fit(X,y,effort):
    """Linear scores, plus the score every model gets on the average list of every other model."""
    names=np.array(sorted(set(y)));mean,sd=X.mean(0),X.std(0)+1e-9;Z=(X-mean)/sd;M=np.array([Z[y==c].mean(0) for c in names])
    d=Z-M[np.searchsorted(names,y)];S=d.T@d/len(Z);p=len(S);S=(1-SHRINK)*S+SHRINK*np.trace(S)/p*np.eye(p);hard=np.isin(effort,["xhigh","max","ultra"])
    for a in SHIFTED:
        if ((y==a)&hard).any() and ((y==a)&(effort=="low")).any():v=Z[(y==a)&hard].mean(0)-Z[(y==a)&(effort=="low")].mean(0);S=S+SHIFT*np.outer(v,v)
    W=np.linalg.solve(S,M.T);b=-.5*(M.T*W).sum(0)
    return names,W/sd[:,None],b-(mean/sd)@W,M@W+b

def typical(s,table,i,rivals):
    """How far the scores sit on model i's side of its closest rival, less how oddly they are spread."""
    usual=table[i,i]-table[i];lead=s[i]-s;o=np.arange(len(s))!=i;u,l=usual[o],lead[o]
    along=(l@u)/(u@u);return (lead[rivals]/usual[rivals]).min()-SPREAD*np.sqrt(((l-along*u)**2).mean()/(u@u/len(u)))

def measure(names,s,table):
    co=np.array([q.company(n) for n in names]);listed=np.isin(names,list(LISTED));made=co=="random"
    i=np.where(listed,s,-np.inf).argmax();j=np.where(made,-np.inf,s).argmax();usual=table[i,i]-table[i];lead=s[i]-s
    close=[k for k in np.flatnonzero(listed) if k==i or lead[k]<GAP or lead[k]<RATIO*usual[k]]
    return dict(random=float(s[made].max()-s[~made].max()),name=float(typical(s,table,i,~listed)),company=float(typical(s,table,j,co!=co[j])),
        close=[str(names[k]) for k in sorted(close,key=lambda k:-s[k])],first=str(co[j]))

def answer(m,name,company):
    if m["random"]>=RANDOM:return "random",[]
    if m["random"]<0:
        c={q.company(a) for a in m["close"]}
        if m["name"]>=name and len(c)==1:
            if len(m["close"])<=MOST:return ("exact" if len(m["close"])==1 else "short list"),m["close"]
            return "company",sorted(c)
        if m["first"] in q.OURS and m["company"]>=company:return "company",[m["first"]]
    return "unknown",[]

D=None
def init(path):
    global D
    D=dict(np.load(path))

def groups(ix,k):
    d=defaultdict(list)
    for i in ix:d[tuple(str(D[a][i]) for a in ("source","model","env","route","effort"))].append(i)
    for key,v in sorted(d.items()):
        v=np.random.default_rng(zlib.crc32(repr(key).encode())).permutation(v)
        for j in range(0,len(v)-k+1,k):yield key,v[j:j+k]

def who(m):return "random" if m.startswith("random") else "listed" if m in LISTED else "older" if q.company(m) in q.OURS else "other company"

def work(job):
    """One source, prompt fold and quarter of the unlisted models. Lists from another source are scored without that source in training."""
    source,e,g=job;m=D["model"];fold=np.array([zlib.crc32(a.encode())%6 for a in D["env"]])
    away=np.array([who(a) in ("older","other company") and q.fold(a if q.company(a) in q.OURS else q.company(a))==g for a in m]);known=np.isin([who(a) for a in m],["listed","random"])
    if source=="held":te=D["source"]=="held";tr=D["source"]!="held"
    else:te=(D["source"]==source)&(fold==e);tr=(fold!=e)&((D["source"]!=source)|(source in ("ref","syn")))
    tr&=~away;te=np.flatnonzero(te&(away|known));names,W,b,table=fit(D["X"][tr],m[tr],D["effort"][tr]);s=np.zeros((len(m),len(names)));s[te]=D["X"][te]@W+b
    return [(k,key[0],key[1],measure(names,s[ix].mean(0),table)) for k in (1,2,3) for key,ix in groups(te,k)]

AIMS={1:(.05,.06),2:(.03,.06),3:(.03,.06)}  # share of unlisted models given a listed name; of other companies given a listed company
def choose(rows,aim):
    n=Counter((a,m) for a,m,_ in rows);w=np.array([min(1/8,1/n[a,m]) for a,m,_ in rows]);kind=np.array([who(m) for _,m,_ in rows])
    def cut(mask,field,share):
        z=np.array([r[2][field] if r[2]["random"]<0 and (field=="name" or r[2]["first"] in q.OURS) else -99 for r in rows])[mask];o=np.argsort(-z)
        return round(float(z[o][np.searchsorted(np.cumsum(w[mask][o])/w[mask].sum(),share)])+.005,2)
    c=dict(name=cut(np.isin(kind,["older","other company"]),"name",aim[0]),company=cut(kind=="other company","company",aim[1]));r=defaultdict(Counter)
    for (_,m,v),x in zip(rows,w):
        a,l=answer(v,**c);r[who(m)][a if a in ("unknown","random") else a+(" right" if right(a,l,m) else " wrong")]+=x
    return dict(c,balanced_percent={a:{b:round(100*v/sum(t.values()),1) for b,v in sorted(t.items())} for a,t in r.items()})

def tune(path):
    init(path);jobs=[(s,e,g) for s in ("ref","mt","old","syn") for e in range(6) for g in range(4)]+[("held",0,g) for g in range(4)]
    with ProcessPoolExecutor(4,initializer=init,initargs=(path,)) as p:R=[r for v in p.map(work,jobs) for r in v]
    out={k:choose([r[1:] for r in R if r[0]==k],a) for k,a in AIMS.items()};CUTS.write_text(json.dumps(out,indent=1)+"\n");print(json.dumps(out,indent=1))

def save(path,keep,out):
    """keep: sources to train on."""
    init(path);u=np.isin(D["source"],keep);names,W,b,table=fit(D["X"][u],D["model"][u],D["effort"][u])
    out.write_text(json.dumps(dict(source="Dubias reference data (MIT, 567fb2bf8c38) and ModelTrace (MIT, 9dfc8ae9e6a1)",models=names.tolist(),bias=np.round(b,4).tolist(),
        weights=np.round(W,3).tolist(),table=np.round(table,2).tolist()),separators=(",",":")));print(out.stat().st_size,"bytes",len(names),"models")

def page():
    """Everything the browser copy needs in one file."""
    cuts={k:dict(name=c["name"],company=c["company"]) for k,c in json.loads(CUTS.read_text()).items()}
    (HERE/"page/model.json").write_text(json.dumps(dict(json.loads(MODEL.read_text()),cuts=cuts,listed=sorted(LISTED),rule=dict(gap=GAP,ratio=RATIO,spread=SPREAD,random=RANDOM,most=MOST)),separators=(",",":")))

def score(p,lists):
    return measure(np.array(p["models"]),(np.array([q.features(a) for a in lists])@np.array(p["weights"])+p["bias"]).mean(0),np.array(p["table"]))

def name(texts):
    p=json.loads(MODEL.read_text());cuts=json.loads(CUTS.read_text());lists=[a for a in (q.numbers(t)[:300] for t in texts) if len(a)>=165]
    if not lists:return "too short",[],{}
    m=score(p,lists);c=cuts[str(min(len(lists),3))];return *answer(m,c["name"],c["company"]),m

if __name__=="__main__":
    if sys.argv[1]=="tune":tune(sys.argv[2])
    elif sys.argv[1]=="build":save(sys.argv[2],["ref","old","held","res","mt","syn"],MODEL)
    elif sys.argv[1]=="page":page()
    else:
        with open(sys.argv[2],encoding="utf-8") as f:print(*name([l for l in f if l.strip() and l[0]!="#"]))
