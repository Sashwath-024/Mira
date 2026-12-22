"""Chronological speech only, from published transcripts. No trading or network inference."""
from collections import Counter,defaultdict
from .matched import (predict,ex,hf,get,HF,ROOT,file,save,ensure,hashlib,pi,quote,softmax,TARGETS,work,
                      json,re,threadpool_limits,np,digest)
from mira.storage import staging
from .transfer import panels,LogisticRegression
from scipy.special import expit
REPORT=ROOT/"reports/weekly940.json"
ART=ex.RUN/"weekly940.npz"
PINS=("e41341f2cf12bcb9ca595f73372084dfcf207e2f","5f25499b840d00f031f4246a71817241117ec685","c65c53beeeea0a54f35189d398a91cdb12fbfc26")
LABELS=("gpt-6.2-sol","gemini-4-hydrogen","claude-sonnet-5-5")
IDS=[TARGETS.index(m) for m in LABELS]

def speech(lines):
    if not lines or lines[-1]["k"]!="say" or sum(l["k"]=="say" for l in lines)!=1:return ""
    s=lines[-1]["x"]
    if not isinstance(s,str) or len(s)>8192 or work.MARKER.search(s) or re.search(r"@|api.?key|secret|password|bearer ",s,re.I):return ""
    s=re.sub(r"https?://\S+|0x[a-f0-9]+|[A-Za-z]:[\\/]\S+|/\S+|[a-z0-9_-]{32,}"," ",s,flags=re.I)
    s=re.sub(r"\b(?:openai|google|anthropic|account|agent|chatgpt)\b"," ",s,flags=re.I)
    return pi.mask(re.sub(r"\d+([.,]\d+)*","#",s))

def week(i,prior):
    k="lockoutgate/3model-mainnet-week"+str(i)
    v=PINS[i-1]
    a,=[r for r in hf("/"+k+"/tree/"+v+"?recursive=true") if r["path"]==f"transcripts_week{i}.jsonl"]
    ensure(0<a["size"]<=26666666,"scope")
    b=get(HF+"datasets/"+k+"/resolve/"+v+"/"+quote(a["path"]),a["size"])
    ensure(len(b)==a["size"] and hashlib.sha256(b).hexdigest()==a["lfs"]["oid"],"bytes")
    audit=defaultdict(Counter)
    rows=[]
    seen=set()
    tokens=set()
    for l in b.splitlines():
        r=json.loads(l)
        m=r["model"]
        ensure(m in LABELS,"version")
        key=(r["session_id"],r["tick"])
        ensure((key,m) not in seen,"duplicate tick")
        seen.add((key,m))
        audit[m]["attempts"]+=1
        text=speech(r["lines"])
        if not text:audit[m]["ineligible"]+=1;continue
        tok=ex.token(text)
        if tok in prior:audit[m]["earlier"]+=1;continue
        if tok in tokens:audit[m]["repeat"]+=1
        audit[m]["eligible"]+=1
        tokens.add(tok)
        rows.append((key,int(r["t"]),LABELS.index(m),text))
    prior.update(tokens)
    print(i,dict(audit),flush=True)
    return rows,dict(source=k,revision=v,sha=a["lfs"]["oid"],audit=audit)

def train_model(a,background):
    ts=[r[3] for r in a]
    y=np.array([r[2] for r in a])
    out={}
    for name,data,labels in [("class",ts,y),("domain",ts+background,[1]*len(ts)+[0]*len(background))]:
        for k in ["word","char"]:
            vec=ex.features(k)
            x=vec.fit_transform(data)
            clf=LogisticRegression(alpha=.2,max_iter=400,class_weight="balanced").fit(x,labels)
            ensure(max(clf.n_iter_)<400,"fit")
            prefix=name+k
            out[prefix+"w"]=clf.coef_
            out[prefix+"b"]=clf.intercept_
            out[prefix+"v"]=np.frombuffer(json.dumps(vec.get_feature_names_out().tolist()).encode(),dtype=np.uint8)
            out[prefix+"idf"]=vec.idf_
    return out

def apply(par,ts,part):
    values=[]
    for k in ("word","char"):
        p=part+k
        vec=ex.features(k).set_params(vocabulary=json.loads(par[p+"v"].tobytes()))
        vec.fit(["initialize"])
        vec.idf_=par[p+"idf"]
        values.append(vec.transform(ts)@par[p+"w"].T+par[p+"b"])
    return np.mean(values,0)

def variants(par,ts,base):
    q=softmax(apply(par,ts,"class"),axis=1)
    w=expit(apply(par,ts,"domain")-par["center"])
    pure=np.zeros_like(base)
    pure[:,IDS]=q
    local=base.copy()
    local[:,IDS]=q*base[:,IDS].sum(1,keepdims=True)
    return dict(narrow=pure,within=local,mixture=(1-w)*base+w*pure),w

def matched(rows):
    times=defaultdict(list)
    for key,t,_,_ in rows:times[key].append(t)
    return np.array([len(times[key])==3 and max(times[key])-min(times[key])<=300 for key,*_ in rows])

def stats(rows,z):
    y=np.array([IDS[r[2]] for r in rows])
    valid=matched(rows)
    ok=z.argmax(1)==y
    sessions=sorted(set(r[0][0] for r in rows),key=lambda s:min(t for (k,_),t,*_ in rows if s==k))
    ratios=np.array([ok[[r[0][0]==s for r in rows]].mean() for s in sessions])
    n=len(sessions)
    ensure(n>=2,"sessions")
    idx=np.random.default_rng(940).integers(n-1,size=(5000,(n+1)//2))
    blocks=np.stack([idx,idx+1],axis=2).reshape(5000,-1)[:,:n]
    return dict(n=len(y),correct=int(ok.sum()),matched=int(valid.sum()),matched_hits=int(ok[valid].sum()),
        per_session=ratios.tolist(),interval=np.quantile(ratios[blocks].mean(1),[.025,.975]).tolist(),
        by={m:[int((y==j).sum()),int(ok[y==j].sum())] for m,j in zip(LABELS,IDS)})

def main():
    train,_,_,_=panels()
    bg=[r.text for a in train.values() for r in a]
    prior={ex.token(t) for t in bg}
    a,m1=week(1,prior)
    par=train_model(a,bg)
    b,m2=week(2,prior)
    par["center"]=np.array((np.median(apply(par,bg,"domain"))+np.median(apply(par,[r[3] for r in b],"domain")))/2)
    if not ART.exists():
        with staging(ART) as path:
            with path.open("wb") as f:np.savez_compressed(f,**par)
    with np.load(ART,allow_pickle=False) as saved:
        for k,v in par.items():np.testing.assert_allclose(v,saved[k])
    c,m3=week(3,prior)
    ensure(max(t for _,t,*_ in a)<min(t for _,t,*_ in b) and max(t for _,t,*_ in b)<min(t for _,t,*_ in c),"dates")
    ts=[r[3] for r in c]
    methods=predict(ts)
    extra,w=variants(par,ts,methods["original"])
    result=dict(sha=digest(ART),sources=[m1,m2,m3],activation=int((w>=.5).sum()),
        tests={k:stats(c,z) for k,z in (methods|extra).items()})
    print([(k,v["correct"],v["matched_hits"]) for k,v in result["tests"].items()])
    if REPORT.exists():ensure(file(REPORT)==result,"replay")
    else:save(REPORT,result)
if __name__=="__main__":
    with threadpool_limits(1):work.guarded(main)
