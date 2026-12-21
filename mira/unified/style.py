"""An exploratory, item-centered writing-style challenger for the single unified panel."""
import re
from collections import defaultdict
import numpy as np
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.preprocessing import normalize
from .exact import collect,Unified,REPORT,RUN,ROOT,TARGETS,ensure,digest,file,save,staging,threadpool_limits
from .chat import restore,inputs,forward,softmax
from mira.current.data import family

ART=RUN/"style.npz"
RESULT=ROOT/"reports/unified-style.json"
FUNCTION=set("a an the and or if of to by in for on about into up over that which not as with is are it we you they but be their this from than will would could can so at each i then no more do have has there one".split())
def shape(t):
    for w in re.findall(r"\w+|[^\w\s]|\s+",t):
        if w.isspace():
            yield "NL"+str(min(3,w.count("\n"))) if "\n" in w else "SP"+str(min(3,len(w)))
        elif w.isdigit():yield "N"+str(min(5,len(w)))
        elif w.isalpha():
            if w.lower() in FUNCTION:yield w
            else:yield ("A" if w.isupper() else "T" if w.istitle() else "w")+str(min(10,len(w)))
        else:yield w if len(w)==1 else "X"
def vector(ts):
    return HashingVectorizer(tokenizer=lambda t:list(shape(t)),token_pattern=None,lowercase=False,n_features=8192,
                             ngram_range=(1,3),alternate_sign=False).transform(ts).toarray()

def train(data):
    total=defaultdict(list)
    centers=[]
    for name,a in data.items():
        mat=vector([r.text for r in a])
        centers.append(mat.mean(0))
        groups=defaultdict(list)
        for i,r in enumerate(a):groups[r.source,r.group].append(i)
        for ids in groups.values():mat[ids]-=mat[ids].mean(0)
        mat=normalize(mat)
        for label in set(r.model for r in a):
            total[label].append(mat[[r.model==label for r in a]].mean(0))
    proto=normalize(np.stack([np.mean(total[k],0) for k in TARGETS]))
    with staging(ART) as tmp:
        with tmp.open("wb") as f:np.savez_compressed(f,center=np.mean(centers,0),proto=proto)
    return dict(sha=digest(ART),linear=digest(REPORT))

def load_style(info):
    ensure(digest(ART)==info["sha"] and info["linear"]==digest(REPORT),"style")
    with np.load(ART,allow_pickle=False) as a:return dict(a)

def combine(ts,z,p,params):
    sim=normalize(vector(ts)-params["center"])@params["proto"].T
    log=np.log(.05+p[:,[family(m) for m in TARGETS]])
    return z+5*sim+.6*log

def main():
    data,test=collect()
    info=file(RESULT) if RESULT.exists() else train(data)
    params=load_style(info)
    model=Unified()
    old,_=restore()
    scores={}
    for key,a in test.items():
        parts=[]
        for i in range(0,len(a),64):
            ts=[r.text for r in a[i:i+64]]
            x,_,_=inputs(old,ts)
            p=softmax(forward(x,old["stack"]),axis=1)[:,:3]
            parts.append(combine(ts,model.scores(ts)["mean"],p,params))
        z=np.vstack(parts)
        hit=np.array([r.model==TARGETS[j] and bool(r.text) for r,j in zip(a,z.argmax(1))])
        scores[key]=dict(correct=int(hit.sum()),n=len(a),distinct=len(set(z.argmax(1))),
           per={m:[int(hit[[r.model==m for r in a]].sum()),sum(r.model==m for r in a)] for m in TARGETS})
        print(key,int(hit.sum()),len(a),flush=True)
    save(RESULT,{**info,"tests":scores})
if __name__=="__main__":
    with threadpool_limits(limits=1):main()
