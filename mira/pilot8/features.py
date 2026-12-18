"""Label-free same-question features. No model ID, time, token or stop metadata."""
import re,json
import numpy as np
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.preprocessing import normalize


def bytegrams(t):
    # Reversible byte representation, including standalone bytes.
    s=t.encode("utf-8").decode("latin1")
    for n in range(1,6):
        for i in range(len(s)-n+1):
            yield s[i:i+n]


def properties(t,task):
    """Static response descriptors. Never evaluate generated source."""
    compact=t.strip()
    numeric=re.findall(r"-?\d+",t)
    words=t.split()
    wanted=task["answer"]
    exact=bool(wanted is not None and compact==wanted)
    compliant=False
    parsed=False
    if task["kind"]=="numeric":
        compliant=bool(re.fullmatch(r"\s*-?\d+\s*,\s*-?\d+\s*,\s*-?\d+\s*",t))
        exact=compliant and ",".join(numeric)==wanted
    elif task["kind"]=="logic":
        head=re.match(r"(?i)^(YES|NO)\b",compact)
        compliant=bool(head)
        exact=bool(head and head[1].upper()==wanted)
    elif task["kind"]=="record" and wanted is not None:
        try:
            obj=json.loads(t)
            compliant=type(obj) is type(wanted)
            exact=compliant and obj==wanted
        except (ValueError,RecursionError):
            pass
    elif task["kind"] in ("code","repair"):
        # Conservative lexical structure only.
        parsed=bool(re.search(r"(?m)^\s*def\s+\w+\s*\(",t))
        compliant=parsed and "return" in t and len(t.splitlines())<=6
    length=max(1,len(t))
    return [np.log1p(len(t)),np.log1p(len(words)),np.log1p(len(t.splitlines())),
            len(set(words))/max(1,len(words)),np.log1p(len(numeric)),exact,compliant,parsed,
            compact.endswith("."),compact.startswith(chr(96)),t!=compact,
            *[t.count(ch)/length for ch in "\n \t{}[]():;,.'\"-*/#"+chr(96)],
            *[sum(fn(ch) for ch in t)/length for fn in (str.isdigit,str.isalpha,str.isupper)],
            *[bool(re.search(x,t)) for x in (r"\bfor\b",r"\breturn\b",r"\bif\b",r"\belse\b",r"\bimport\b",
                r"\blambda\b",r"\bset\b",r"\bCounter\b",r"(?m)^\d+\.",r"(?i)\byes\b",r"(?i)\bno\b")]]


def surface(t):
    return re.sub(r"[a-zA-Z]+","W",re.sub(r"\d+","0",t))


def cosine(texts,lo,hi):
    # Local counts, no document frequency or training across queries.
    if not any(len(t)>=lo for t in texts):
        return np.zeros((len(texts),len(texts)))
    x=normalize(CountVectorizer(analyzer="char",lowercase=False,ngram_range=(lo,hi)).fit_transform(texts))
    return (x@x.T).toarray()


def compare(refs,queries,task):
    """refs is 10 × draws. Return comparisons [queries, candidate, features]."""
    draws=len(refs[0])
    refs=[t for pair in refs for t in pair]
    n=len(refs)
    texts=refs+list(queries)
    good=np.array(list(map(bool,texts)))
    props=np.array([properties(t,task) for t in texts],float)
    key=np.array(texts,dtype=object)
    norm=np.array([" ".join(t.casefold().split()) for t in texts],dtype=object)
    def eq(x):
        return (x[:,None]==x[None,:]).astype(float)
    similarity=np.stack([cosine(texts,1,5),cosine(texts,3,5),cosine(list(norm),1,3),
                         cosine([surface(t) for t in texts],1,4),
                         eq(key),eq(norm)],-1)
    valid=good[:n].reshape(10,draws)
    ok=valid.any(1)
    count=valid.sum(1).clip(min=1)
    def average(x):
        v=x.reshape(len(x),10,draws,-1)
        return (v*valid[None,:,:,None]).sum(2)/count[None,:,None]
    sims=average(similarity[n:,:n])
    diff=average(abs(props[n:,None]-props[None,:n]))
    # Two exchangeable references supply a same-model consistency estimate.
    idx=np.arange(n).reshape(10,draws)
    selfsim=similarity[idx[:,0],idx[:,-1]]
    if draws==1:
        selfsim[:]=0
    selfsim=np.where(valid.all(1)[:,None],selfsim,0.)
    # Reference-to-other-reference affinity captures how generic each candidate is.
    peer=average(similarity[:n,:n])
    other=ok[None,:]&(np.arange(n)[:,None]//draws!=np.arange(10))
    generic=(peer*other[:,:,None]).sum(1)/other.sum(1,keepdims=True).clip(min=1)
    generic=average(generic[None])[0]
    def centered(x):
        return x-(x*ok[None,:,None]).sum(1,keepdims=True)/max(1,ok.sum())
    rel=centered(sims)
    sf=[sims,rel,sims-generic,sims-selfsim,rel*selfsim,rel*(1-generic),
        rel/(.1+np.sqrt((rel**2*ok[None,:,None]).sum(1,keepdims=True)/max(1,ok.sum())))]
    shape=np.concatenate([diff,centered(diff)],-1)
    text=np.concatenate([a[:,:,:4] for a in sf],-1)
    exact=np.concatenate([a[:,:,4:] for a in sf],-1)
    # Constant dimensions across candidates cannot change a ranking.
    return dict(full=np.concatenate([shape,text,exact],-1),no_exact=np.concatenate([shape,text],-1),
                shape=shape,cosine=sims[:,:,0],ok=good[n:,None]&ok[None,:])
