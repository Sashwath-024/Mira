"""Replies for study 973. OpenRSI is read only with --final. Text stays local. See research/study973.md."""
import gzip,json,re,sys,zlib
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import Pool
import numpy as np
from . import collect966 as c6,collect972 as c2
from .collect965 import ROOT,ag,co
from .collect963 import job
OUT=ROOT/"data/agent973";TEXT=lambda w:OUT/f"{w}973.jsonl.gz";BANK=lambda w:OUT/f"bank{w}.npz"
ROBOT=("keplerccc/agentic-robotics-coding-traces","74453daf13fd2c9166bfbaaf2d3f2c51a7cb1f65");OPEN=("OpenRSI-Foundation/OpenRSI-AI-Infra-Bench-Logs","899eb3ebe50feb117125fd4a7b534b7d72cc6695")
MODEL={"moonshotai/kimi-k3":"kimi-k3","deepseek/deepseek-v4-pro-0813":"deepseek-v4-pro-0813"}
FINAL={"antigravity-gemini-4-carbon-high":"gemini-4-carbon","claude-code-claude-opus-5-5":"claude-opus-5-5","codex-gpt-6-astra":"gpt-6-astra","dsh-deepseek-v4.1-flash-m17":"deepseek-v4.1-flash-1017","kimi-code-kimi-k3.1-pro-m17":"kimi-k3.1-pro","zcode-glm-5.3":"glm-5.3"}

def gunzip(b,cap=200_000_000):
    """One gzip stream with a hard limit on its expanded size."""
    d=zlib.decompressobj(31);o=d.decompress(b,cap)
    return b"" if d.unconsumed_tail else o

def spoken(m):
    c=m.get("content")
    return "\n".join(a["text"] for a in c if isinstance(a,dict) and a.get("type")=="text" and a.get("text")) if isinstance(c,list) else c if isinstance(c,str) else ""

def pick(ms,n,low,key):
    """Closing message and up to n others of a least length, by hash."""
    ms=[m for m in ms if isinstance(m,str) and m.strip() and "<think" not in m]
    if not ms:return []
    rest=sorted({m for m in ms[:-1] if len(m)>=low and m!=ms[-1]},key=lambda m:ag.h("973/"+key+m))[:n]
    return ([("final",ms[-1])] if len(ms[-1])>=40 else [])+[("step",m) for m in rest]

def roller(j):
    repo,sha,p,h,m=j;out=[]
    rs=[r for r in c6.lines(c6.fetch(repo,sha,p)) if r.get("messages")];rs.sort(key=lambda r:ag.h("973/"+str(r.get("sample"))+str(r.get("run_index"))))
    for r in rs[:150]:
        ms=r["messages"];ms=json.loads(ms) if isinstance(ms,str) else ms
        out.append(("roller",r["task_id"],m,h,c6.choose([a.get("content") for a in ms if a["role"]=="assistant" and isinstance(a.get("content"),str)])))
    return out

def robot(j):
    r,n=j;ms=[]
    for x in c6.lines(gunzip(c6.fetch(*ROBOT,r["trace_path"]))) if r["has_full_trace"] else []:
        m=x.get("message");it=x.get("item") or {}
        if x.get("type")=="assistant" and isinstance(m,dict) and not x.get("isSidechain"):ms.append(spoken(m))
        elif x.get("type")=="item.completed" and it.get("type")=="agent_message":ms.append(it.get("text"))
    if r["result_text"] and r["result_text"] not in ms:ms.append(r["result_text"])
    task=str(r["run_id"]).split("/")[-2] if r["run_id"] else "none"
    return [("robot",task,MODEL.get(r["model"],r["model"]),r["harness"],pick(ms,n,60,str(r["session_id"])))]

def codex(t):
    """Agent messages of a plain Codex transcript: the text under a lone 'codex' line."""
    out=[];cur=None
    for l in t.split("\n"):
        if l.strip() in ("codex","exec","user","thinking","tokens used","file update","apply_patch") or re.match(r"(?:file update:|exec$|tool |mcp: )",l):
            if cur:out.append("\n".join(cur).strip())
            cur=[] if l.strip()=="codex" else None
        elif cur is not None:cur.append(l)
    if cur:out.append("\n".join(cur).strip())
    return [m for m in out if m]

def openrsi(j):
    p,label=j;b=c6.fetch(*OPEN,p,limit=400_000_000)
    ms=codex(b.decode("utf-8","replace")) if "codex-" in p else [spoken(r["message"]) for r in c6.lines(b) if r.get("type")=="assistant" and isinstance(r.get("message"),dict)]
    return [("openrsi",p.split("/")[0],label,p.split("/")[1],pick(ms,29,80,p))]

def jobs(which):
    if which=="final":return [(openrsi,(p,FINAL[p.split("/")[1]])) for p in json.loads((OUT/"openrsi.json").read_text()) if p.endswith("/agent_output.txt")]
    a=c2.load("roller");J=[]
    for p,_ in a["files"]:
        h=next((h for h in (*c2.HARNESS,"openclaw") if p.startswith(f"data/{h}-") and p.endswith(".jsonl")),None);m=p[len(f"data/{h}-"):-6] if h else ""
        if h and m in ("deepseek-v4.1-flash-1017","glm-5.3-flash","kimi-k3","kimi-k3.1-pro"):J.append((roller,(a["id"],a["sha"],p,h,m)))
    sys.path.insert(0,str(ROOT/"data/pilot11-reader"));import pyarrow.parquet as pq
    R=pq.read_table(OUT/"sessions.parquet",columns=["run_id","harness","model","session_id","has_full_trace","trace_path","result_text"]).to_pylist();n=Counter()
    for r in sorted(R,key=lambda r:ag.h("973/"+str(r["session_id"]))):
        m=str(r["model"])
        if m in ("None","human-in-the-loop") or m.endswith("[1m]") or not (r["has_full_trace"] or r["result_text"]):continue
        n[m]+=1
        if n[m]<=100:J.append((robot,(r,10 if "/" in m else 5 if m.startswith("gpt") else 3)))
    return J

def main(which):
    J=jobs(which);print(which,len(J),"files",flush=True)
    with ThreadPoolExecutor(3 if which=="final" else 5) as pool:found=[r for x in pool.map(lambda j:j[0](j[1]),J) for r in x]
    seen=set();c=Counter();R=[]
    if which=="final":
        from .bank965 import texts as t5
        from .bank966 import texts as t6
        from . import bank970
        seen={r[5] for r in t5()}|{r[5] for r in t6()}|{r[5] for w in ("train","cal") for r in bank970.rows(w)}|{r[5] for r in rows("train")}
    for s,task,m,h,ms in found:
        c["runs"]+=1
        for kind,t in ms:
            t=c6.tidy(t);tok=co.ex.token(t) if t else ""
            if not tok or len(t)<40:c["short or masked "+s]+=1;continue
            if tok in seen:c["duplicate"]+=1;continue
            seen.add(tok);R.append([c6.role(m),which,s+"/"+task,s,m,tok,kind,t,h])
    with gzip.open(TEXT(which),"wt",encoding="utf-8") as f:
        for r in R:f.write(json.dumps(r,ensure_ascii=False)+"\n")
    ts=[r[7] for r in R]
    with Pool(6) as pool:x=np.vstack(pool.map(job,[ts[i:i+256] for i in range(0,len(ts),256)]))
    np.savez_compressed(BANK(which),ids=np.asarray([r[:7] for r in R]),x=x)
    n={" | ".join(k):v for k,v in sorted(Counter((r[3],r[8],r[4]) for r in R).items())}
    (ROOT/f"reports/collect973-{which}.json").write_text(json.dumps(dict(counts=c,replies=n),indent=1),encoding="utf-8",newline="\n");print(dict(c));print(json.dumps(n))

def rows(which):return [json.loads(l) for l in gzip.open(TEXT(which),"rt",encoding="utf-8")]
def read(which):
    with np.load(BANK(which),allow_pickle=False) as a:ids,x=a["ids"],a["x"]
    ts=[r[7] for r in rows(which)]
    return {str(n):(ids[m],x[m].astype(np.float32),[t for t,k in zip(ts,m) if k]) for n in sorted(set(ids[:,3])) for m in [ids[:,3]==n]}
if __name__=="__main__":main("final" if "--final" in sys.argv else "train")
