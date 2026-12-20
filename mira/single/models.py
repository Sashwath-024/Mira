"""Single-answer model comparison with array-only inference."""
import re,hashlib
from collections import Counter
import numpy as np
from scipy.special import softmax
from sklearn.feature_extraction.text import HashingVectorizer,TfidfTransformer
from sklearn.preprocessing import normalize,StandardScaler
from sklearn.linear_model import LogisticRegression
from .data import BASE,ROOT,SEED,file,digest,direct,ensure,clean
from .net import ByteCNN,load_file,tensor,predict,SEEDS

VEC=HashingVectorizer(analyzer="char",ngram_range=(1,5),lowercase=False,n_features=65536,
                      alternate_sign=False,norm=None)


def shape(t):
    a=t.split()
    n=max(1,len(t))
    counts=Counter(t)
    return [np.log1p(len(t)),np.log1p(len(a)),np.log1p(len(t.splitlines())),len(set(a))/max(len(a),1),
        len(counts)/n,t.startswith(" "),t!=t.strip(),t.endswith("."),t.isdigit(),t.isupper(),
        *[sum(fn(x) for x in t)/n for fn in (str.isdigit,str.isalpha,str.isupper,str.isspace)],
        *[counts[c]/n for c in ".,:;!?-+=$#()[]{}*/'\"_\n"+chr(96)],
        *[bool(re.search(p,t)) for p in (r"(?m)^[-*] ",r"(?m)^\d+\.",r"\\[a-z]+",r"\*\*",r"—",r"\d\.\d")]]


def train(x,y,s,bge):
    keep=(s=="fit")&(x!="")
    texts=x[keep]
    labels=y[keep]
    ensure(np.array_equal(labels.reshape(-1,4),np.tile(np.arange(4),(len(labels)//4,1))),"paired fit")
    features=np.array(list(map(shape,texts)))
    out={}
    def fit(name,a,target=labels):
        clf=LogisticRegression(alpha=1.,max_iter=800,tol=1e-5).fit(a,target)
        ensure(clf.n_iter_.max()<800,"convergence")
        out[name+"_coef"]=clf.coef_
        out[name+"_bias"]=clf.intercept_
    for name,table in (("length",features[:,:1]),("shape",features)):
        sc=StandardScaler().fit(table)
        out[name+"_mu"]=sc.mean_
        out[name+"_sd"]=sc.scale_
        fit(name,sc.transform(table))
    a=VEC.transform(texts)
    tf=TfidfTransformer(sublinear_tf=True).fit(a)
    out["idf"]=tf.idf_
    a=tf.transform(a)
    fit("char",a)
    rng=np.random.default_rng(SEED)
    fit("permuted",a,rng.permuted(labels.reshape(-1,4),axis=1).ravel())
    fit("bge",bge[keep])
    return out


def cnn_bank():
    meta=file(BASE/"network.json")
    ensure(re.fullmatch(r"single-cnn-\d+",meta["run"]),"directory")
    folder=direct(ROOT/"runs"/meta["run"])
    ensure(digest(folder/"receipt.json")==meta["receipt"],"receipt")
    info=file(folder/"receipt.json")
    ensure(info["code"]==digest(ROOT/"mira/single/net.py") and info["data"]==digest(ROOT/"reports/single-data.json"),"inputs")
    result=[]
    for seed in SEEDS:
        name=f"byte-{seed}.safetensors"
        ensure(digest(folder/name)==info["files"][name],"network drift")
        net=ByteCNN()
        net.load_state_dict(load_file(str(folder/name)))
        result.append(net.eval())
    return result


def outputs(params,nets,x,bge):
    def proba(name,a):
        return softmax(a@params[name+"_coef"].T+params[name+"_bias"],axis=1)
    features=np.array(list(map(shape,x)))
    out={}
    for name,table in (("length",features[:,:1]),("shape",features)):
        out[name]=proba(name,(table-params[name+"_mu"])/params[name+"_sd"])
    counts=VEC.transform(x)
    counts.data=np.log(counts.data)+1
    tf=normalize(counts.multiply(params["idf"]))
    for k in ("char","permuted"):
        out[k]=proba(k,tf)
    out["bge"]=proba("bge",bge)
    tokens=tensor(x)
    seeds=[]
    for seed,net in zip(SEEDS,nets,strict=True):
        p=softmax(predict(net,tokens),axis=1)
        out[f"cnn{seed}"]=p
        seeds.append(p)
    out["cnn"]=np.mean(seeds,axis=0)
    out["ensemble"]=(out["char"]+out["cnn"]+out["bge"])/3
    out["with_shape"]=(3*out["ensemble"]+out["shape"])/4
    for p in out.values():
        ensure(np.isfinite(p).all(),"scores")
        p[x==""]=.25
    return out


def thresholds(prob):
    return {k:float(np.sort(p.max(1))[int(np.ceil(len(p)*.1))-1]) for k,p in prob.items()}
