"""Test-only physics answers from Yale NLP, MIT. Never used for fitting or choices."""
import gzip,json
from collections import Counter
import numpy as np
from .collect962 import fetch,EXTRA,src,work,ex,ag,ROOT
from .collect963 import RAW
from .intake944 import features,threadpool_limits
REPO="yale-nlp/physics-verified-model-outputs"
FILES={"gpt-6-astra":"gpt-6-astra","gpt-6-luna":"gpt-6-luna","gpt-6-sol":"gpt-6-sol","DeepSeek-V4.1-Flash":"deepseek-v4.1-flash","Qwen3.8-27B":"qwen3.8-27b"}

def texts():
    with gzip.open(RAW/"text-yale963.json.gz","rt",encoding="utf-8") as f:return json.load(f)

def main():
    rev=json.loads(fetch("https://huggingface.co/api/datasets/"+REPO))["sha"]
    ids=[];ts=[];c=Counter();seen=set()
    for f,name in FILES.items():
        for line in fetch(f"https://huggingface.co/datasets/{REPO}/resolve/{rev}/predictions/{f}.jsonl").splitlines():
            a=json.loads(line);t=a.get("response")
            t=src.matched.clean(EXTRA.sub("[masked]",t)) if isinstance(t,str) and len(t)>80 and not work.pi.BAD.search(t) else ""
            tok=ex.token(t) if t else ""
            if not tok or tok in seen:c[name+" dropped"]+=1;continue
            seen.add(tok);ids.append(("test","yale",str(a["id"]),"stop",name,tok));ts.append(t);c[name]+=1
    with gzip.open(RAW/"text-yale963.json.gz","wt",encoding="utf-8") as f:json.dump({i[5]:t for i,t in zip(ids,ts)},f)
    with threadpool_limits(1):x=np.vstack([features(ts[i:i+256]) for i in range(0,len(ts),256)])
    np.savez_compressed(RAW/"yale963.npz",ids=np.asarray(ids),x=x.astype(np.float16))
    ag.record(ROOT/"reports/yale963.json",dict(source=REPO,rev=rev,counts=c));print(rev[:8],dict(c))
if __name__=="__main__":main()
