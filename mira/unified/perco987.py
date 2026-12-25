"""Study 987: one count-based language model per company against the usual classifier."""
import glob,hashlib,json,re,sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from scipy.sparse import hstack
CO={"openai":"gpt","anthropic":"claude","google":"gemini","moonshotai":"kimi","qwen":"qwen","deepseek":"deepseek"}
NAMES=sorted(CO.values())
MASK=re.compile(r"\b(?:chat ?gpt|gpt[-\w.]*|openai|claude|anthropic|gemini|gemma|google|deepmind|kimi|moonshot(?:ai)?|qwen[-\w.]*|alibaba|tongyi|deepseek[-\w.]*|helium|argon|neon|carbon)\b",re.I)
QUOTES=str.maketrans({"\u2018":"'","\u2019":"'","\u201c":'"',"\u201d":'"',"\u00a0":" ","\u202f":" "})

def clean(t,plain=False):
    t=MASK.sub("[m]",t.translate(QUOTES)).replace("\r","")
    if plain:
        t=re.sub(r"(?m)^\s*(?:#+|[-*\u2022]|\d+[.)])\s+","",t);t=re.sub(r"[*_`#|]","",t)
        t=re.sub(r"\n\s*\n+","\n",t)
    return t.strip()

def bench(root):
    """Rows of (split, question, company or other, model, text)."""
    raw=[]
    for v in("v2/latest","latest"):
        for p in json.load(open(f"{root}/data/{v}/manifest.json"))["sources"]["responses_files"]:
            for l in open(f"{root}/{p}"):
                if not l.strip():continue
                a=json.loads(l);t=a.get("response_text");org,name=a["model_id"].split("/",1)
                if a.get("status")!="ok" or a.get("response_finish_reason") not in("stop","completed") or a.get("response_refusal") or not isinstance(t,str) or len(t)<200 or org in("openrouter","stealth"):continue
                raw.append((v[:2]=="v2",a["question_id"],CO.get(org,"other"),name,t))
    qs=sorted({r[1] for r in raw if r[0]},key=lambda k:hashlib.sha256(("963/"+k).encode()).hexdigest())
    part={k:"train" if i<50 else "choose" if i<65 else "test" for i,k in enumerate(qs)}
    seen=set();out=[]
    for v2,q,c,m,t in raw:
        if t in seen:continue
        seen.add(t);out.append((part[q] if v2 else "train",q,c,m,t))
    return out

def deseret(root):
    out=[]
    for p in sorted(glob.glob(root+"/runs/*/open_responses.jsonl")):
        for l in open(p):
            if not l.strip():continue
            a=json.loads(l);m=a["model"].lower();t=a.get("text")
            if not a["call_ok"] or not isinstance(t,str) or len(t)<200:continue
            local=":" in m or m=="phi4-mini"
            c=next((c for c in NAMES if c in m),"other")
            if "gemma" in m or local and c!="other":continue
            out.append(("new",a["question_id"],c,m,t))
    return out

def symbols(t,kind):
    return [min(ord(c),1023) for c in t.lower()] if kind=="char" else re.findall(r"\w+|[^\w ]",t.lower())

class Counts:
    """Witten-Bell smoothed n-gram counts with 64-bit hashed contexts."""
    def __init__(self,order,size):self.order=order;self.size=size
    def keys(self,docs):
        P=np.uint64(1099511628211);out=[[] for _ in range(self.order+1)]
        for d in docs:
            x=np.concatenate([np.zeros(self.order,np.uint64),np.asarray(d,np.uint64)+np.uint64(1)])
            n=len(d);h=np.full(n,np.uint64(1469598103934665603));out[0].append(h.copy())
            for k in range(1,self.order+1):
                h=(h^x[self.order-k:self.order-k+n])*P;h^=h>>np.uint64(29);out[k].append(h.copy())
        w=np.concatenate([np.asarray(d,np.uint64) for d in docs])
        return [np.concatenate(o) for o in out],w
    @staticmethod
    def join(h,w):return (h^(w+np.uint64(7)))*np.uint64(0x9E3779B97F4A7C15)
    def fit(self,docs):
        H,w=self.keys(docs);self.T=[]
        for h in H:
            g,first,c=np.unique(self.join(h,w),return_index=True,return_counts=True)
            u,n=np.unique(h,return_counts=True);_,t=np.unique(h[first],return_counts=True)
            self.T.append((g,c,u,n,t))
        return self
    @staticmethod
    def get(u,v,x):
        i=np.minimum(np.searchsorted(u,x),len(u)-1);return np.where(u[i]==x,v[i],0)
    def score(self,docs):
        return np.concatenate([self.part(docs[i:i+150]) for i in range(0,len(docs),150)])
    def part(self,docs):
        H,w=self.keys(docs);p=np.full(len(w),1/self.size)
        for h,(g,c,u,n,t) in zip(H,self.T):
            a=self.get(g,c,self.join(h,w));N=self.get(u,n,h);D=self.get(u,t,h)
            p=np.where(N>0,(a+D*p)/np.maximum(N+D,1),p)
        e=np.cumsum([len(d) for d in docs]);s=np.concatenate([[0],np.cumsum(np.log(p))])
        return (s[e]-s[np.concatenate([[0],e[:-1]])])/np.array([len(d) for d in docs])

def take(rows,cap,seed=0):
    """Texts in turn from each model until the character budget is met."""
    r=np.random.default_rng(seed);by={}
    for i in r.permutation(len(rows)):by.setdefault(rows[i][3],[]).append(rows[i][4])
    out=[];n=0
    while n<cap and any(by.values()):
        for m in sorted(by):
            if by[m] and n<cap:t=by[m].pop();out.append(t);n+=len(t)
    return out

def one(job):
    kind,order,size,train,docs=job
    return Counts(order,size).fit(train).score(docs)

def lm(kind,order,train,texts,cap,pool):
    vocab=None
    if kind=="word":
        c=Counter(w for r in train for w in symbols(r[4],kind));vocab={w:i+1 for i,(w,n) in enumerate(c.most_common(60000)) if n>1}
    enc=lambda t:np.array([vocab.get(w,0) for w in symbols(t,kind)] if vocab else symbols(t,kind),np.uint32)
    size=len(vocab)+1 if vocab else 1024;docs=[enc(t) for t in texts]
    groups=[take([r for r in train if r[2]==c],cap) for c in NAMES]+[take(train,cap)]
    s=list(pool.map(one,[(kind,order,size,[enc(t) for t in g],docs) for g in groups]))
    return np.stack(s[:-1],1)-s[-1][:,None]

def usual(train,texts):
    k=[r for r in train if r[2]!="other"];X=[r[4] for r in k];y=[r[2] for r in k];A=[];B=[]
    for v in(TfidfVectorizer(analyzer="char",ngram_range=(2,4),sublinear_tf=True,min_df=5,max_features=150000,dtype=np.float32),
             TfidfVectorizer(ngram_range=(1,2),token_pattern=r"\w+|[^\w\s]",sublinear_tf=True,min_df=3,max_features=100000,dtype=np.float32)):
        A.append(v.fit_transform(X));B.append(v.transform(texts))
    m=LogisticRegression(C=10,class_weight="balanced",max_iter=150).fit(hstack(A).tocsr(),y)
    assert list(m.classes_)==NAMES
    return m.decision_function(hstack(B).tocsr())

def recall(S,y,use):
    p=np.array(NAMES)[S.argmax(1)];r={c:float((p[use&(y==c)]==c).mean()) for c in NAMES if (use&(y==c)).any()}
    return float(np.mean(list(r.values()))),r,Counter(p[use&(y!="other")])

def main(bs,de,plain):
    rows=[(*r[:4],clean(r[4],plain)) for r in bench(bs)+deseret(de)]
    train=[r for r in rows if r[0]=="train"];ev=[r for r in rows if r[0]!="train"];texts=[r[4] for r in ev]
    part=np.array([r[0] for r in ev]);y=np.array([r[2] for r in ev])
    cap=min(sum(len(r[4]) for r in train if r[2]==c) for c in NAMES)
    with ProcessPoolExecutor(3) as pool:
        S={"B char":lm("char",7,train,texts,cap,pool),"C word":lm("word",2,train,texts,cap,pool)}
    S["A usual"]=usual(train,texts);ch=(part=="choose")&(y!="other")
    Z=np.hstack([s/s[ch].std() for s in S.values()])
    S["D mixed"]=LogisticRegression(C=.1,class_weight="balanced",max_iter=1000).fit(Z[ch],y[ch]).decision_function(Z)
    out={"plain":plain,"characters per company":cap,"counts":{p:dict(Counter(y[part==p])) for p in("choose","test","new")}}
    for n in sorted(S):
        s=S[n];top=s.max(1);d={}
        for p in("choose","test","new"):
            m,r,c=recall(s,y,part==p);d[p]={"mean":round(m,3),"by":{k:round(v,3) for k,v in r.items()},"said":dict(c)}
        cut=np.quantile(top[ch],.1)
        d["kept at 90%"]={p+" "+g:round(float((top[(part==p)&((y=="other")==(g=="outside"))]>=cut).mean()),3) for p in("test","new") for g in("known","outside")}
        out[n]=d
    np.savez_compressed(f"/tmp/s987{'p' if plain else ''}.npz",part=part,y=y,model=np.array([r[3] for r in ev]),q=np.array([r[1] for r in ev]),**{k[0]:v for k,v in S.items()})
    return out

if __name__=="__main__":
    out=main(sys.argv[1],sys.argv[2],sys.argv[3]=="plain");print(json.dumps(out,indent=1))
