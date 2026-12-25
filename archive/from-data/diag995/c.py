"""Counterfactual quote marks, encoder only (its company head and version head). Nothing is fitted."""
import functools;print=functools.partial(print,flush=True)
import sys;sys.path[:0]=["data/atlas-gpu","."]
import re,json,numpy as np
from collections import Counter
from mira.unified import encoder963 as en,encoder991 as e1,encoder993 as e3,collect992 as c2,score991 as s1
from mira.unified.collect969 import company
from mira.unified.train962 import K,FAM,torch
def straight(t):return re.sub("[‘’]","'",re.sub("[“”]",'"',t))
def curly(t):
    t=re.sub(r"(^|[\s(\[—–])\"",r"\1“",t);t=t.replace('"',"”");t=re.sub(r"(^|[\s(\[—–“])'",r"\1‘",t);return t.replace("'","’")
def nodash(t):return re.sub(r"\s*—\s*",", ",t)
def run(m,ts):
    seqs=en.tok(ts);jobs=[]
    for i,s in enumerate(seqs):q=min(3,max(1,-(-len(s)//en.LEN)));jobs+=[(i,s[a:a+en.LEN]) for a in {int(x) for x in np.linspace(0,max(0,len(s)-en.LEN),q)}]
    jobs.sort(key=lambda j:-len(j[1]));c=np.zeros((len(ts),7))
    with torch.no_grad(),torch.autocast("cuda",dtype=torch.bfloat16):
        for i in range(0,len(jobs),64):
            b=jobs[i:i+64];_,f=m(*en.batch([s for _,s in b]));f=f.float().log_softmax(1).cpu().numpy()
            for (j,_),q in zip(b,f):c[j]+=q
    return c[:,:6].argmax(1)
m=en.trained(e1.CKPT);i,_,ts=c2.read("app");lab=np.array([company(a) for a in i[:,4]])
T={"as is":ts,"straight":[straight(t) for t in ts],"curly":[curly(t) for t in ts],"straight, no dash":[nodash(straight(t)) for t in ts]};O={k:run(m,v) for k,v in T.items()}
for a in ("claude-sonnet-5-5","gpt-app-undated","gemini-4-hydrogen","deepseek-app-undated"):
    q=i[:,4]==a
    for k,p in O.items():print("APP",a,k,int((p==lab)[q].sum()),"of",int(q.sum()),dict(Counter(s1.NAME[z] for z in p[q]).most_common(3)))
d=s1.sources();i,_,ts=d["SpeechMap"];lab=np.array([company(a) for a in i[:,4]]);ix=np.random.default_rng(995).choice(len(ts),3000,replace=False);lab=lab[ix];ts=[ts[j] for j in ix]
for k,f in (("as is",lambda t:t),("straight",straight),("curly",curly)):
    p=run(m,[f(t) for t in ts]);print("SPEECHMAP",k,{s1.NAME[c]:f"{int((p==c)[lab==c].sum())}/{int((lab==c).sum())}" for c in range(6)},"Claude called",dict(Counter(s1.NAME[z] for z in p[lab==1]).most_common(3)),"GPT called",dict(Counter(s1.NAME[z] for z in p[lab==0]).most_common(3)))
