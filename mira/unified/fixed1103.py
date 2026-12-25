"""Study 1103: do a few fixed ordinary questions name the exact version, also when the thinking setting is new?

    python -m mira.unified.fixed1103 <bullshit-benchmark clone>
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
import json,re,sys,zlib
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from .lean989 import Reader,STRAIGHT
from .perco987 import CO

WANT=re.compile(r"gpt-6|gemini-4|kimi-k(2\.6|3)|claude-(opus|fable|sonnet)-5|claude-haiku-5\.5|qwen4|qwen3\.8-max|deepseek-v4\.1")
LOW=("low","none","minimal")

def load(root):
    """Rows of (question, company, version, low or high thinking, text) for the listed models."""
    out=[];seen=set()
    for p in json.load(open(f"{root}/data/v2/latest/manifest.json"))["sources"]["responses_files"]:
        for l in open(f"{root}/{p}"):
            if not l.strip():continue
            a=json.loads(l);t=a.get("response_text");org,m=a["model_id"].split("/",1)
            if org not in CO or not WANT.match(m) or m.endswith("-pro") and m.startswith("gpt") or a.get("status")!="ok" or a.get("response_finish_reason") not in("stop","completed") or not isinstance(t,str) or len(t)<100 or t in seen:continue
            seen.add(t);out.append((a["question_id"],CO[org],m,"low" if a["model_reasoning_level"] in LOW else "high",STRAIGHT(t)))
    return out

def asked(P,y,q,k,rng,n=200):
    """k questions put to one version; scores averaged. Returns (true, best guess, second guess)."""
    out=[]
    for c in np.unique(y):
        i=np.flatnonzero(y==c)
        for _ in range(n if k>1 else 1):
            for s in ([rng.choice(i,k,replace=False)] if k>1 else i[:,None]):o=np.argsort(-P[s].mean(0));out.append((c,o[0],o[1]))
    return np.array(out)

def job(a):
    root,design,seed=a;R=load(root);ms=sorted({r[2] for r in R});co=[next(r[1] for r in R if r[2]==m) for m in ms]
    qs=sorted({r[0] for r in R});new={x for x in qs if zlib.crc32(f"1103/{seed}/{x}".encode())%4==0}
    e=np.array([r[3] for r in R]);u=np.array([r[0] in new for r in R]);y=np.array([ms.index(r[2]) for r in R])
    tr,te={"same thinking, new questions":(~u,u),"new thinking, same questions":(e=="low",e=="high"),"new thinking, new questions":((e=="low")&~u,(e=="high")&u),"high to low, same questions":(e=="high",e=="low")}[design]
    T=[r[4] for r in R];r=Reader([t for t,b in zip(T,tr) if b]);n=np.bincount(y[tr],minlength=len(ms));w=(tr.sum()/len(ms)/n[y[tr]]);m=r.fit(y[tr],w)
    P=np.log(m.predict_proba(r.see([t for t,b in zip(T,te) if b]))+1e-9);out={};rng=np.random.default_rng(seed);C=np.array(co)
    for k in(1,3,5,10):
        A=asked(P,y[te],None,k,rng);v=defaultdict(list)
        for c,g,h in A:v[ms[c]].append((g==c,co[g]==co[c],c in(g,h),ms[g]))
        out[k]={x:(float(np.mean([b[0] for b in z])),float(np.mean([b[1] for b in z])),float(np.mean([b[2] for b in z])),max(set(b[3] for b in z),key=[b[3] for b in z].count)) for x,z in v.items()}
    return design,seed,out

def main(root):
    J=[(root,d,s) for d,ss in(("same thinking, new questions",(0,1)),("new thinking, same questions",(0,)),("high to low, same questions",(0,)),("new thinking, new questions",(0,1))) for s in ss]
    with ProcessPoolExecutor(3) as p:D=list(p.map(job,J))
    res={}
    for d in dict.fromkeys(j[1] for j in J):
        O=[o for a,_,o in D if a==d];res[d]={k:{m:[*np.mean([o[k][m][:3] for o in O],0).round(3).tolist(),O[0][k][m][3]] for m in O[0][k]} for k in O[0]}
        for k,v in res[d].items():print(d,k,"exact %.2f company %.2f in top two %.2f"%tuple(np.mean([x[:3] for x in v.values()],0)))
        print("   five questions:",{m:(x[0],x[3]) for m,x in res[d][5].items() if x[0]<.9})
    return res

if __name__=="__main__":
    r=main(sys.argv[1]);json.dump(r,open("reports/score1103.json","w"),indent=1)
