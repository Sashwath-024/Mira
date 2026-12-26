"""Study 1201: three ordinary questions that split Gemini 4 Argon from Carbon.

    python -m mira.unified.twin1201 fetch            download the public replies (MIT) into data/study1201
    python -m mira.unified.twin1201 check            held-out results and question ranking
    python -m mira.unified.twin1201 name replies/    one text file per reply, all from the same AI

BullshitBench by Peter Gostev, MIT, fixed at commit REV. Nothing downloaded is run as code.
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
import hashlib,json,sys,urllib.request,warnings
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from .lean989 import Reader,STRAIGHT

REV="2c095e3b62a047655a19218d98e3ba4f45b7fe7e";BASE=f"https://raw.githubusercontent.com/petergpt/bullshit-benchmark/{REV}/"
DATA=Path(__file__).resolve().parents[2]/"data/study1201";PAIR=("argon","carbon")
CUTS=(None,2000,1000)      # also learn from shortened copies, or short app replies would all look like Argon
PICKED=("fin_rm_01","leg_pnf_01","sw_ce_01")   # best ranked question in each of three fields

def get(p):
    with urllib.request.urlopen(urllib.request.Request(BASE+p,headers={"User-Agent":"research-client"}),timeout=60) as r:return r.read()

def lines(p):
    b=get(p);want=Path(p).stem.removeprefix("sha256-")
    if hashlib.sha256(b).hexdigest()!=want:raise SystemExit("checksum differs: "+p)
    return [l for l in b.decode("utf-8").split("\n") if any(f'"google/gemini-4-{v}"' in l for v in PAIR)]

def fetch():
    DATA.mkdir(parents=True,exist_ok=True);files=json.loads(get("data/v2/latest/manifest.json"))["sources"]["responses_files"]
    with ThreadPoolExecutor(8) as x:rows=[l for k in x.map(lines,files) for l in k]
    (DATA/"replies.jsonl").write_text("\n".join(rows),encoding="utf-8",newline="\n");(DATA/"questions.json").write_bytes(get("data/v2/latest/questions.json"));print(len(rows),"replies saved")

def load():
    """(question, 0 Argon or 1 Carbon, thinking, text) for every finished reply."""
    A=[json.loads(l) for l in (DATA/"replies.jsonl").read_text(encoding="utf-8").split("\n") if l]
    return [(a["question_id"],PAIR.index(a["model_id"].rsplit("-",1)[1]),a["model_reasoning_level"],a["response_text"]) for a in A if a["model_id"].rsplit("-",1)[1] in PAIR and a["status"]=="ok" and a["response_finish_reason"]=="stop"]

def fit(texts,y):
    """A scorer: above 0 leans to Carbon, below 0 to Argon. Names, formatting and curly quotes are removed first."""
    texts,y=[t[:n] for n in CUTS for t in texts],np.tile(y,len(CUTS))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore");r=Reader([STRAIGHT(t) for t in texts]);m=r.fit(y,np.ones(len(y)))
    return lambda new:m.decision_function(r.see([STRAIGHT(t) for t in new]))

def held(R,seed,train=None,test=None,k=10):
    """Score every reply with a reader that never saw its question."""
    q=np.array([r[0] for r in R]);y=np.array([r[1] for r in R]);e=np.array([r[2] for r in R]);T=np.array([r[3] for r in R],object)
    Q=np.unique(q);g=dict(zip(np.random.default_rng(seed).permutation(Q),np.arange(len(Q))%k));f=np.array([g[a] for a in q]);s=np.full(len(R),np.nan)
    def one(i):
        a=(f!=i)&((e==train) if train else True);b=(f==i)&((e==test) if test else True);return b,fit(T[a],y[a])(T[b])
    from joblib import Parallel,delayed
    for b,p in Parallel(8,prefer="processes")(delayed(one)(i) for i in range(k)):s[b]=p
    return s

def verdict(s):return PAIR[int(np.mean(s)>0)]

def groups(s,y,n=3,reps=2000,seed=0):
    r=np.random.default_rng(seed);i=np.flatnonzero(~np.isnan(s));return float(np.mean([(s[r.choice(i[y[i]==c],n,replace=False)].mean()>0)==c for c in (0,1) for _ in range(reps)]))

def check():
    R=load();y=np.array([r[1] for r in R]);q=np.array([r[0] for r in R]);e=np.array([r[2] for r in R]);out={"replies":len(R),"held out":{}};S=[]
    for n,a,b in (("new questions",None,None),("new questions, low to high","low","high"),("new questions, high to low","high","low")):
        s=held(R,0,a,b);i=~np.isnan(s);out["held out"][n]=dict(one=round(float(((s[i]>0)==y[i]).mean()),3),three=round(groups(s,y),3))
        if a is None:S=[s]+[held(R,k) for k in (1,2)]
    m=np.mean(S,0)*(2*y-1);Q=np.unique(q);L,H=({k:float(m[(q==k)&(e==t)].mean()) for k in Q} for t in ("low","high"))
    out["low_high_correlation"]=round(float(np.corrcoef([L[k] for k in Q],[H[k] for k in Q])[0,1]),2)
    # Rank by the weaker of the two thinking settings, and only questions whose four replies all came out right.
    sure=[k for k in Q if (m[q==k]>0).all()];out["all four right"]=len(sure);out["ranked"]=[[k,round(min(L[k],H[k]),3)] for k in sorted(sure,key=lambda k:-min(L[k],H[k]))[:15]]
    return out

def name(folder):
    R=load();score=fit([r[3] for r in R],[r[1] for r in R]);F=sorted(Path(folder).glob("*.txt"));s=score([f.read_text(encoding="utf-8") for f in F])
    for f,v in zip(F,s):print(f.stem,verdict([v]),round(float(v),2))
    print("together",verdict(s),round(float(s.mean()),2))

if __name__=="__main__":
    if sys.argv[1]=="fetch":fetch()
    elif sys.argv[1]=="name":name(sys.argv[2])
    else:r=check();print(json.dumps(r));Path("reports/score1201.json").write_text(json.dumps(r,indent=1)+"\n")
