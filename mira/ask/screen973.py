"""Study 973. Can one fixed question ("list ~300 numbers") name the model?

Reads the MIT-licensed Dubias reference file and prints aggregate results as JSON.
    git clone https://github.com/Ikaleio/dubias   (commit 567fb2bf8c38)
    python -m mira.ask.screen973 dubias/data/unified_reference.jsonl
Needs numpy and scikit-learn. CPU only, about a minute.
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
import json,re,sys,zlib
from collections import Counter,defaultdict
from concurrent.futures import ProcessPoolExecutor
import numpy as np

TARGETS="""gpt-6-astra gpt-6-luna gpt-6-sol gpt-6.1-sol gpt-6.1-terra gpt-6.2-astra gpt-6.2-sol gpt-6.3-astra
claude-sonnet-5 claude-fable-5 claude-opus-5 claude-fable-5.1 claude-opus-5.5 claude-sonnet-5.5 claude-haiku-5.5
claude-fable-5.2 claude-opus-5.6 claude-sonnet-5.6 gemini-4-argon gemini-4-carbon gemini-4-hydrogen gemini-4-neon
gemini-helium kimi-k3.1-pro kimi-k3 kimi-k2.6 qwen4-35b-a3b qwen4-max qwen3.8-max-0902 deepseek-v4.1-flash
deepseek-v4.1-flash-1017 deepseek-v4.1-flash-1214""".split()
TWINS={"gpt-6.1-sol":"gpt-6-astra"}  # the source treats these two as one fingerprint
TOP=355

def company(m):return re.match(r"[a-z]+",m).group()
OURS={company(m) for m in TARGETS}

def numbers(text):
    """Longest run of integers 1..355; a letter or an out-of-range number ends a run."""
    best=[];run=[]
    for t in re.findall(r"\d+|[A-Za-z]",text)+["x"]:
        if t.isdigit() and 1<=int(t)<=TOP:run.append(int(t))
        else:
            if len(run)>len(best):best=run
            run=[]
    return best

def share(c):c=np.asarray(c,float).ravel();return np.sqrt((c+.5)/(c.sum()+.5*len(c)))

def features(a):
    a=np.array(a);n=len(a);z=a-a.mean();last=a%10;bin16=(a-1)*16//TOP;bin8=(a-1)*8//TOP
    moves=np.zeros((8,8));np.add.at(moves,(bin8[:-1],bin8[1:]),1)
    digits=np.zeros((10,10));np.add.at(digits,(last[:-1],last[1:]),1)
    return np.concatenate([share(np.bincount(a-1,minlength=TOP)),
        *[share(np.bincount(bin16[i*n//4:(i+1)*n//4],minlength=16)) for i in range(4)],
        share(np.bincount(last,minlength=10)),share(moves),share(digits),
        share(np.histogram(np.abs(np.diff(a)),[0,1,10,20,40,60,90,120,160,220,356])[0]),
        [(z[:-k]*z[k:]).mean()/z.var() for k in range(1,9)],[len(set(a.tolist()))/n]])

def load(path):
    X=[];rows=[];seen=set();dropped=0
    with open(path,encoding="utf-8") as f:batches=[json.loads(l) for l in f]
    for r in batches:
        m=r["model"]["id"]
        if str(r["request"]["model"]).endswith("gpt-6.1-sol"):m="gpt-6.1-sol"
        cell=r["source"]["channel"]+" "+str(r["request"].get("reasoning_effort"))
        for s in r["samples"]:
            env=re.match(r"environment-\d+",s["condition"]);a=numbers(s["text"])[:s["expected_count"]];key=tuple(a)
            if not env or len(a)<max(80,.55*s["expected_count"]) or key in seen:dropped+=1;continue
            seen.add(key);X.append(features(a));rows.append((m,env.group(),cell))
    m,e,c=map(np.array,zip(*rows));return np.array(X),m,e,c,dropped

def fit(X,y):
    from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
    mean,sd=X.mean(0),X.std(0)+1e-9;k=len(set(y))
    model=LinearDiscriminantAnalysis(solver="lsqr",shrinkage=.5,priors=np.full(k,1/k)).fit((X-mean)/sd,y)
    return model.classes_,lambda q:model.decision_function((q-mean)/sd)

def groups(m,e,c,ix,k):
    """Non-overlapping groups of k replies sharing model, prompt setting and route."""
    d=defaultdict(list)
    for i in ix:d[m[i],e[i],c[i]].append(i)
    for (label,_,_),v in sorted(d.items()):
        v=np.random.default_rng(zlib.crc32(repr(v).encode())).permutation(v)
        for j in range(0,len(v)-k+1,k):yield str(label),v[j:j+k]

DATA=None
def init(path):
    global DATA
    DATA=load(path)

def closed(env):
    X,m,e,c,_=DATA;t=np.isin(m,TARGETS);tr=t&(e!=env);te=np.flatnonzero(t&(e==env));names,score=fit(X[tr],m[tr])
    s=np.zeros((len(m),len(names)));s[te]=score(X[te]);out=[]
    for k in (1,2,3):
        for y,ix in groups(m,e,c,te,k):
            o=names[np.argsort(-s[ix].mean(0))[:2]];out.append((k,y,str(o[0]),str(o[1]),env))
    return out

def fold(name):return zlib.crc32(name.encode())%4
def unlisted(job):
    """Whole outside companies, and older releases of listed companies, absent from training."""
    env,g=job;X,m,e,c,_=DATA;t=np.isin(m,TARGETS)
    held=np.array([a not in TARGETS and fold(a if company(a) in OURS else company(a))==g for a in m])
    tr=(e!=env)&~held;te=np.flatnonzero((e==env)&(held|t));names,score=fit(X[tr],m[tr]);s=np.zeros((len(m),len(names)));s[te]=score(X[te])
    a=np.flatnonzero(np.isin(names,TARGETS));b=np.flatnonzero(~np.isin(names,TARGETS));out=[]
    for k in (1,3):
        for y,ix in groups(m,e,c,te,k):
            v=s[ix].mean(0);top=a[v[a].argmax()];kind="listed" if y in TARGETS else "older" if company(y) in OURS else "other company"
            out.append((k,kind,y,str(names[top]),float(v[top]-v[b].max()),env))
    return out

def same(a,b):return TWINS.get(a,a)==TWINS.get(b,b)
def interval(hits,envs):
    """95% interval over prompt settings."""
    n=sorted(set(envs));h=np.array([sum(x for x,v in zip(hits,envs) if v==u) for u in n]);t=np.array([envs.count(u) for u in n])
    i=np.random.default_rng(973).integers(0,len(n),(4000,len(n)));return [round(float(q),3) for q in np.quantile(h[i].sum(1)/t[i].sum(1),[.025,.975])]

def main(path):
    init(path);X,m,e,c,dropped=DATA;envs=sorted(set(e));out=dict(replies=len(m),dropped=dropped,targets_missing=[t for t in TARGETS if t not in set(m)],unlisted=len(set(m)-set(TARGETS)),settings=len(envs))
    with ProcessPoolExecutor(4,initializer=init,initargs=(path,)) as pool:
        A=[r for v in pool.map(closed,envs) for r in v];B=[r for v in pool.map(unlisted,[(v,g) for v in envs for g in range(4)]) for r in v]
    out["listed only"]={}
    for k in (1,2,3):
        r=[a for a in A if a[0]==k];hit=[same(a[1],a[2]) for a in r];by=defaultdict(list)
        for a,h in zip(r,hit):by[a[1]].append((h,a[2]))
        out["listed only"][k]=dict(n=len(r),exact=sum(a[1]==a[2] for a in r),exact_twins_joined=sum(hit),interval=interval(hit,[a[4] for a in r]),
            per_model_mean=round(float(np.mean([np.mean([h for h,_ in v]) for v in by.values()])),3),
            in_top_two=sum(same(a[1],a[2]) or same(a[1],a[3]) for a in r),company=sum(company(a[1])==company(a[2]) for a in r),
            by={y:[sum(h for h,_ in v),len(v),Counter(p for h,p in v if not h).most_common(2)] for y,v in sorted(by.items())})
    out["with unlisted models"]={}
    for k in (1,3):
        K=[b for b in B if b[0]==k and b[1]=="listed"]
        for keep in (.95,.9,.8):
            wrong=defaultdict(lambda:[0,0]);kept=right=0
            for v in envs:  # the cut for each setting comes from the other settings
                cut=np.quantile([b[4] for b in K if b[5]!=v],1-keep)
                for b in B:
                    if b[0]!=k or b[5]!=v:continue
                    if b[1]=="listed":kept+=b[4]>=cut;right+=b[4]>=cut and same(b[2],b[3])
                    else:wrong[b[1]][0]+=b[4]>=cut;wrong[b[1]][1]+=1
            out["with unlisted models"][f"{k} replies, aim to keep {keep}"]=dict(listed=len(K),kept=int(kept),kept_right=int(right),wrongly_named={a:list(map(int,b)) for a,b in wrong.items()})
    print(json.dumps(out,indent=1))
if __name__=="__main__":main(sys.argv[1])
