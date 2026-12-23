"""Sealed sets for study 992: essays by 18 models with --essay, and real app answers with --app. Text stays local."""
import csv,gzip,json,sys
from collections import Counter
from multiprocessing import Pool
import numpy as np
from . import collect991 as c1
from .collect963 import job
from .collect965 import ROOT
OUT=ROOT/"data/ntl992";SHA={"weatherhead-vault.csv":"9b18c22881d7860d57c0e07a8cbcd15999821bfa47200c2ce3c5dea4f2253f43","movie-responses.csv":"c66ed243c38507b803482148d5abf001d2e6668eb6aff9a16b310e3dae39929b"}
APP={"ChatGPT":"gpt-app-undated","Claude":"claude-sonnet-5-5","Gemini":"gemini-4-hydrogen","DeepSeek":"deepseek-app-undated","Google AI Mode":"gemini-search-mode","Grok":"grok-app","Perplexity":"perplexity-app"}
flat=lambda t:" ".join(t.split()).lower()

def rows(n):
    import hashlib;csv.field_size_limit(10**8);b=(OUT/n).read_bytes();assert hashlib.sha256(b).hexdigest()==SHA[n],n;return list(csv.DictReader(open(OUT/n,encoding="utf-8-sig",newline="")))

def essay():
    sys.path.insert(0,str(ROOT/"data/pilot11-reader"));import pyarrow.parquet as pq
    R=rows("weatherhead-vault.csv");pool={flat(t) for t in pq.read_table(c1.check(c1.POOL),columns=["text"])["text"].to_pylist()};train={flat(r[7]) for r in c1.rows("pool") if r[1]=="train"}
    bad={r["cluster"] for r in R if flat(r["text"]) in train};keep=[r for r in R if flat(r["text"]) not in pool and r["cluster"] not in bad];print("in pool",sum(flat(r["text"]) in pool for r in R),"groups dropped",len(bad),"left",len(keep))
    return [("final","essay",r["cluster"],"qwen3.8-max-0902" if r["model"]=="qwen3.8-max" else r["model"],r["text"]) for r in keep]

def app():
    out=[]
    for r in rows("movie-responses.csv"):
        m=APP[r["platform"]]
        if r["outcome"]!="answer":continue
        if r["platform"]=="Claude" and r["model_shown"]!="Sonnet 5.5":m="claude-app-undated"
        if r["platform"]=="Gemini" and "4 Hydrogen" not in r["model_shown"]:m="gemini-app-undated"
        out.append(("final","app",r["inquiry_id"],m,r["answer_text"]))
    return out

def main(which):
    R=list(c1.clean(essay() if which=="essay" else app(),set()))
    # Held releases are only a training rule. Here every row is scored.
    with gzip.open(OUT/f"{which}992.jsonl.gz","wt",encoding="utf-8") as f:
        for r in R:f.write(json.dumps(r,ensure_ascii=False)+"\n")
    ts=[r[7] for r in R]
    with Pool(8) as p:x=np.vstack(p.map(job,[ts[i:i+256] for i in range(0,len(ts),256)]))
    np.savez(OUT/f"bank{which}.npz",ids=np.asarray([r[:7] for r in R]),x=x.astype(np.float16));print(dict(Counter(r[4] for r in R)))

def read(which):
    with np.load(OUT/f"bank{which}.npz",allow_pickle=False) as a:ids,x=a["ids"],a["x"]
    return ids,x.astype(np.float32),[json.loads(l)[7] for l in gzip.open(OUT/f"{which}992.jsonl.gz","rt",encoding="utf-8")]
if __name__=="__main__":main("app" if "--app" in sys.argv else "essay")
