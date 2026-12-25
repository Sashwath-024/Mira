"""Open everyday chats by Kimi K3, Qwen 3.8 Max and DeepSeek V4.1 Flash, and the sealed LinkedIn drafts with --final. Text stays local. See research/study994.md."""
import csv,gzip,hashlib,json,re,sys
from collections import Counter
from multiprocessing import Pool
import numpy as np
from . import collect991 as c1
from .collect965 import ROOT,ag
from .collect963 import job
OUT=ROOT/"data/chat994";SOURCES=json.loads((OUT/"sources.json").read_text()) if (OUT/"sources.json").exists() else {}
SHA={"jcudit-k3-chat.parquet":"df79e159994f6ada4c1763dcdd131eecd344b010ec421291d0977dbea629308d","pyrod3v-k3-stem.jsonl":"0187ebe8e34e60019734b9816d9dd8e6c4ec51a7e740a326bac0436832582e28","jackrong-qwen38max.jsonl":"b315dc68f08ff14f56d67bf59ddadaa0bd294b55d0b1e53443a01432d355f7af","luvette-ds41flash.jsonl":"cf29a480d84bc48186f596c5b51b2bb41105a780592f478e64ab99220f745ea4","dolci-opus47.parquet":"6e30e59151a997eeff24979ff3d3010f781d5f15dfbfa0daec10a308ff6ac4fa","gridexis-claude55.jsonl":"f0646b2f93e277d3e1aa89f8b900d2ba3e86747275d3d17169099013a9358817","eloquend-drafts.csv":"ddf152916bc34ab80ed7c81e5695dc84f472dd10c3c5fc5ccac6ab5bc4a0ed93"}
DRAFT={"GPT-6 Luna":"gpt-6-luna","GPT-6.2 Sol":"gpt-6.2-sol","Sonnet 5.5":"claude-sonnet-5-5","Opus 5.5":"claude-opus-5-5","Gemini 4 Neon":"gemini-4-neon","3.5 Flash-Lite":"gemini-3.5-flash-lite"}
answer=lambda t:re.sub(r"^\s*<think>.*?</think>\s*","",t,flags=re.S)
key=lambda p:hashlib.sha256(" ".join(p.split()).lower().encode()).hexdigest()[:16]

def path(n):
    b=(OUT/n).read_bytes();assert hashlib.sha256(b).hexdigest()==SHA[n],n;return OUT/n
def lines(n):return [json.loads(l) for l in path(n).read_text(encoding="utf-8").splitlines() if l.strip()]

def chats():
    sys.path.insert(0,str(ROOT/"data/pilot11-reader"));import pyarrow.parquet as pq
    out=[]
    for r in pq.read_table(path("jcudit-k3-chat.parquet"),columns=["messages","teacher_model","truncated"]).to_pylist():
        m=r["messages"];a=[i for i,x in enumerate(m) if x["role"]=="assistant"]
        if a and "K3" in r["teacher_model"].upper() and not r["truncated"]:out.append(("chat","jcudit",key(next(x["content"] for x in m if x["role"]=="user")),"kimi-k3",m[a[-1]]["content"] or ""))
    for r in lines("pyrod3v-k3-stem.jsonl"):m=r["messages"];out.append(("chat","pyrod3v",key(m[0]["content"]),"kimi-k3",answer(m[-1]["content"])))
    q=[r for r in lines("jackrong-qwen38max.jsonl") if r["domain"]=="finetome_main" and r["meta"]["api_model"]=="Qwen3.8-Max" and "function-calling" not in r["meta"]["upstream_dataset"] and "```" not in r["output"]]
    for r in sorted(q,key=lambda r:ag.h("994/"+r["id"]))[:3000]:out.append(("chat","jackrong",key(r["input"]),"qwen3.8-max-undated",answer(r["output"])))
    out+=[("chat","luvette",key(r["prompt"]),"deepseek-v4.1-undated",r["response"]) for r in lines("luvette-ds41flash.jsonl") if r["category"]!="coding"];return out

def contrast():
    """Claude chats, so that ordinary chat does not come to mean Kimi or Qwen."""
    import pyarrow.parquet as pq
    q=[r for r in pq.read_table(path("dolci-opus47.parquet"),columns=["domain","prompt","text","finish_reason"]).to_pylist() if r["domain"]!="Coding" and r["finish_reason"]=="end_turn" and "```" not in r["text"]]
    out=[("chat","dolci",key(next(m["content"] for m in r["prompt"] if m["role"]=="user")),"claude-opus-4-7",r["text"]) for r in sorted(q,key=lambda r:ag.h("994/"+r["text"][:200]))[:3000]]
    return out+[("chat","gridexis",key(r["question"]),"claude-5.5-mixed",r["answer"]) for r in lines("gridexis-claude55.jsonl")]

def training_row(s,g):
    """All of jcudit, and 70% of the prompts of three others. pyrod3v and gridexis are never trained on."""
    return s=="jcudit" or s in ("jackrong","luvette","dolci") and int(hashlib.sha256(("994 split/"+g).encode()).hexdigest()[:8],16)%10<7

def bank():
    with np.load(OUT/"bankall.npz",allow_pickle=False) as a:ids,x=a["ids"],a["x"]
    ts=[json.loads(l)[7] for l in gzip.open(OUT/"all994.jsonl.gz","rt",encoding="utf-8")];return ids,x,ts,np.array([training_row(s,g) for s,g in zip(ids[:,3],ids[:,2])])

def held():
    ids,x,ts,m=bank();return {"held "+str(n):(ids[q],x[q].astype(np.float32),[t for t,k in zip(ts,q) if k]) for n in sorted(set(ids[:,3])) for q in [(ids[:,3]==n)&~m] if q.any()}

def final():return [("final","eloquend",r["person"],DRAFT[r["model"]],r["reply"]) for r in csv.DictReader(open(path("eloquend-drafts.csv"),encoding="utf-8-sig",newline="")) if r["model"]]

def main(which):
    R=list(c1.clean(final() if which=="final" else chats()+contrast() if which=="all" else chats(),set()))
    with gzip.open(OUT/f"{which}994.jsonl.gz","wt",encoding="utf-8") as f:
        for r in R:f.write(json.dumps(r,ensure_ascii=False)+"\n")
    ts=[r[7] for r in R]
    with Pool(8) as p:x=np.vstack(p.map(job,[ts[i:i+256] for i in range(0,len(ts),256)]))
    np.savez(OUT/f"bank{which}.npz",ids=np.asarray([r[:7] for r in R]),x=x.astype(np.float16));print({f"{a} {b}":n for (a,b),n in Counter((r[3],r[4]) for r in R).items()},"median length",{s:int(np.median([len(r[7]) for r in R if r[3]==s])) for s in {r[3] for r in R}})

def read(which="chat"):
    with np.load(OUT/f"bank{which}.npz",allow_pickle=False) as a:ids,x=a["ids"],a["x"]
    ts=[json.loads(l)[7] for l in gzip.open(OUT/f"{which}994.jsonl.gz","rt",encoding="utf-8")]
    return {str(n):(ids[m],x[m].astype(np.float32),[t for t,k in zip(ts,m) if k]) for n in sorted(set(ids[:,3])) for m in [ids[:,3]==n]}
if __name__=="__main__":main("final" if "--final" in sys.argv else "all" if "--all" in sys.argv else "chat")
