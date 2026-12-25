"""Open pool passages for study 991. The final set is read only with --final. Text stays local. See research/study991.md."""
import csv,gzip,hashlib,json,re,sys
from collections import Counter
from multiprocessing import Pool
import numpy as np
from . import collect966 as c6
from .collect965 import ROOT,ag,co
from .collect963 import job
OUT=ROOT/"data/ntl991";TEXT=lambda w:OUT/f"{w}991.jsonl.gz";BANK=lambda w:OUT/f"bank{w}.npz"
POOL="crtproduction-ntl_open_pool.parquet";FINAL="alisheryusufov-train.csv";SHA={POOL:"f65e5f545949251c561f04674d715569874d3373e4171f074aac79ee3d464607",FINAL:"83416cf6f88ce641e9f48fc3c606727d2690feb381fe0997ebccd230599f2069"}
DEV={"prvsiyan/prvsiyans-extended-name-that-llm-dataset":"prv","zeminglii/ntl-own-exact-route-generations":"zem","earthmaker/ntl-own-prompt-generations":"earth"}
TARGET=("gpt-6-astra","claude-opus-5","claude-sonnet-5","claude-fable-5","kimi-k3","qwen3.8-max-0902","qwen3.8-max-undated");SKIP={"danielandresmiranda/ntl-openrouter-glm-kimi"}

def check(n):
    assert hashlib.sha256((OUT/n).read_bytes()).hexdigest()==SHA[n],n;return OUT/n

def label(m,served):
    m=re.sub(r"^claude-opus-4-(\d)$",r"claude-opus-4-\1",m)
    if m!="qwen3.8-max":return m
    return None if "prime" in served else "qwen3.8-max-0902" if "0902" in served else "qwen3.8-max-undated"

def held(m):return c6.role(m)=="held" or m in ("gpt-5.6-terra","claude-opus-4-8","gemini-3.7-flash")

def clean(rows,seen):
    c=Counter()
    for split,s,g,m,t in rows:
        t=c6.tidy(t);tok=co.ex.token(t) if t else ""
        if not tok or len(t)<40:c["short or masked"]+=1;continue
        if tok in seen:c["duplicate"]+=1;continue
        seen.add(tok);yield ["held" if held(m) else c6.role(m),split,g,s,m,tok,"final",t]
    print(dict(c))

def pool():
    sys.path.insert(0,str(ROOT/"data/pilot11-reader"));import pyarrow.parquet as pq
    R=pq.read_table(check(POOL),columns=["text","model","source_dataset","source_license","also_in","prompt_canon","prompt_group","gen_served_model","flag_near_train_prompt"]).to_pylist()
    assert all(re.search(r"CC0|CC.BY",r["source_license"]) and not re.search(r"NC|ND",r["source_license"]) for r in R)
    dev=[r for r in R if r["source_dataset"] in DEV];prompts={r["prompt_canon"] for r in dev}-{""};words={" ".join(r["text"].split()).lower() for r in dev};n=Counter();each=Counter();out=[]
    for r in dev:
        m=label(r["model"],r["gen_served_model"])
        if m:out.append(("dev",DEV[r["source_dataset"]],r["prompt_canon"] or r["prompt_group"] or "none",m,r["text"]))
    for r in sorted(R,key=lambda r:ag.h("991/"+r["source_dataset"]+r["text"][:200])):
        s=r["source_dataset"];m=label(r["model"],r["gen_served_model"])
        if s in DEV or s in SKIP or not m or held(m) or r["flag_near_train_prompt"] or r["prompt_canon"] in prompts or any(d in r["also_in"] for d in DEV) or " ".join(r["text"].split()).lower() in words:continue
        if n[m]>=(5000 if m in TARGET else 1500) or each[s,m]>=1200:continue
        n[m]+=1;each[s,m]+=1;out.append(("train","ntl:"+s,r["prompt_canon"] or "none",m,r["text"]))
    return out

def final():
    csv.field_size_limit(10**8);n=lambda m:"qwen3.8-max-0902" if m=="qwen3.8-max" else m
    return [("final","alisher",r["ancestry_group_id"],n(r["model"]),r["text"]) for r in csv.DictReader(open(check(FINAL),encoding="utf-8-sig",newline="")) if r["evidence_tier"]!="unverified_gateway"]

def main(which):
    seen=set()
    if which=="final":
        sys.path.insert(0,str(ROOT/"data/pilot11-reader"));import pyarrow.parquet as pq
        inpool={" ".join(t.split()).lower() for t in pq.read_table(check(POOL),columns=["text"])["text"].to_pylist()};rows=final();k=len(rows);rows=[r for r in rows if " ".join(r[4].split()).lower() not in inpool];print("in pool",k-len(rows),"of",k)
    else:rows=pool()
    R=list(clean(rows,seen))
    with gzip.open(TEXT(which),"wt",encoding="utf-8") as f:
        for r in R:f.write(json.dumps(r,ensure_ascii=False)+"\n")
    ts=[r[7] for r in R]
    with Pool(8) as p:x=np.vstack(p.map(job,[ts[i:i+256] for i in range(0,len(ts),256)]))
    np.savez(BANK(which),ids=np.asarray([r[:7] for r in R]),x=x.astype(np.float16))
    n={k:dict(sorted(v.items())) for k in sorted({r[1] if r[1]=="train" else r[3] for r in R}) for v in [Counter(r[4] for r in R if k in (r[1],r[3]))]}
    (ROOT/f"reports/collect991-{which}.json").write_text(json.dumps(n,indent=1),encoding="utf-8",newline="\n");print(json.dumps(n))

def rows(which):return [json.loads(l) for l in gzip.open(TEXT(which),"rt",encoding="utf-8")]
def raw(which):
    with np.load(BANK(which),allow_pickle=False) as a:return a["ids"],a["x"]
def read(which):
    """Sets per held-out source, or the final."""
    ids,x=raw(which);ts=[r[7] for r in rows(which)]
    return {str(n):(ids[m],x[m].astype(np.float32),[t for t,k in zip(ts,m) if k]) for n in sorted(set(ids[:,3])) if not n.startswith("ntl:") for m in [ids[:,3]==n]}
if __name__=="__main__":main("final" if "--final" in sys.argv else "pool")
