"""Visible agent messages from four licensed benchmark releases. See research/study966.md. Text stays local."""
import gzip,json,re,sys,time,urllib.parse,urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from . import collect965 as c5,roster962 as ro
from .collect965 import ROOT,ag,co,src,EXTRA
from .visible import MARKER
OUT=ROOT/"data/agent966";TEXT=OUT/"text966.jsonl.gz";REPORT=ROOT/"reports/collect966.json"
HELD={re.sub(r"\.","-",m.split("/")[1]) if m.startswith("anthropic") else m.split("/")[1] for m in (*ro.NEW_FAMILY,*ro.SIBLING,*ro.CONFIRM)}
DOGMA={"claudeopus5":"claude-opus-5","gemini4carbon":"gemini-4-carbon","gemini4hydrogen":"gemini-4-hydrogen","gpt5.6sol":"gpt-5.6-sol","gpt5.6terra":"gpt-5.6-terra",
 "gpt6.1sol":"gpt-6.1-sol","gpt6.1terra":"gpt-6.1-terra","gpt6.2astra":"gpt-6.2-astra","gpt6.2sol":"gpt-6.2-sol","gpt6astra":"gpt-6-astra","deepseekv4.1flash1017":"deepseek-v4.1-flash-1017",
 "kimik3.1pro":"kimi-k3.1-pro","minimaxm4":"minimax-m4","qwen4max":"qwen4-max","glm5.3":"glm-5.3"}

KEYS=re.compile(r"\b(?:sk-[A-Za-z0-9]|ghp_|gho_|hf_[A-Za-z]{8}|AKIA[0-9A-Z]{8}|xox[bp]-|AIza[0-9A-Za-z])|BEGIN [A-Z ]*PRIVATE KEY")
def tidy(t):
    """Clean public benchmark text by replacing identifiers rather than dropping the reply."""
    if not isinstance(t,str) or not t.strip() or len(t)>32768 or KEYS.search(t):return ""
    t=re.sub(r"(?mi)^\s*(?:analysis|plan)\s*:\s*","",t)
    if MARKER.search(t):return ""
    t=re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+","[email]",t);t=re.sub(r"(?:https?://|[A-Za-z]:[\\/]|(?<![\w<])/)[^\s`'\")]+","[path]",t);t=re.sub(r"[A-Za-z0-9+/=_-]{45,}","[id]",t)
    return src.matched.pi.mask(re.sub(r"\b(?:inkling|hy4|miniMax|codex|anthropic|openai|google)\b","[masked]",EXTRA.sub("[masked]",t),flags=re.I)).strip()

def role(label):
    return "known" if label in ro.KNOWN else "held" if label in HELD or label.startswith(("hy","muse","ergo","nova","intellect")) else "outside"

def release(m):
    return c5.name(re.sub(r"-20\d\d-\d\d-\d\d$","",m)) if m else None

def choose(messages,closing=None):
    """Closing message plus at most two of the longest others."""
    ms=[m for m in messages if isinstance(m,str) and m.strip() and "<think" not in m]
    if closing is None and ms:closing=ms[-1]
    rest=sorted({m for m in ms if m!=closing and len(m)>=200},key=lambda m:(-min(len(m),6000),ag.h(m)))[:2]
    return ([("final",closing)] if closing and len(closing)>=40 and "<think" not in closing else [])+[("step",m) for m in rest]

def fetch(repo,sha,path,rng=None,limit=45_000_000):
    u=f"https://huggingface.co/datasets/{repo}/resolve/{sha}/{urllib.parse.quote(path)}"
    for k in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"research-client"}|({"Range":rng} if rng else {})),timeout=90) as r:b=r.read(limit+1)
            return b if len(b)<=limit else b""
        except OSError:time.sleep(3*(k+1))
    return b""

def lines(b):
    out=[]
    for l in b.split(b"\n"):
        try:out.append(json.loads(l))
        except (ValueError,RecursionError):pass
    return [r for r in out if isinstance(r,dict)]

def nebius():
    sys.path.insert(0,str(ROOT/"data/pilot11-reader"))
    import pyarrow.parquet as pq
    n=Counter();files=sorted(OUT.glob("neb-*.parquet"),key=lambda p:ag.h(p.name))
    for p in files:
        for b in pq.ParquetFile(p).iter_batches(64,columns=["model","instance_id","trajectory"]):
            for r in b.to_pylist():
                label=release(r["model"] if not r["model"].startswith("fable") else "claude-"+r["model"])
                if not label or n[label]>=(320 if label in ro.KNOWN else 100):continue
                n[label]+=1;ev=json.loads(r["trajectory"]).get("events") or []
                close=[e.get("content") for e in ev if e.get("type")=="final_message"]
                yield "nebius",r["instance_id"],label,choose([e.get("content") for e in ev if e.get("type")=="assistant_message"],close[-1] if close else None)

def dogma(job):
    repo,sha,(path,size,_)=job;conf=path.split("/")[0];label=DOGMA[conf.split("_")[1]]
    if size>3_000_000:rows=lines(fetch(repo,sha,path,"bytes=0-1499999"))+lines(fetch(repo,sha,path,"bytes=-1500000"))
    else:rows=lines(fetch(repo,sha,path))
    ms=[];close=None
    for r in rows:
        k=r.get("type");m=r.get("message");it=r.get("item") or {}
        if k=="assistant" and isinstance(m,dict):ms.append(c5.spoken(m.get("content")) or c5.blocks(m.get("content")))
        elif k=="assistant":ms.append(r.get("content"))
        elif k=="item.completed" and it.get("type")=="agent_message":ms.append(it.get("text"))
        elif k=="result" and isinstance(r.get("result"),str) and not r.get("is_error"):close=r["result"]
        elif r.get("event")=="result" and (r.get("result") or {}).get("status")=="SUCCESS":close=r["result"].get("response")
    return "dogma",path.split("__")[-1].split("/")[0],label,choose(ms,close)

def lhtb(job):
    repo,sha,(path,size,_)=job
    try:d=json.loads(fetch(repo,sha,path))
    except ValueError:return "lhtb","",None,[]
    m=str((d.get("agent") or {}).get("model_name","")).split("/")[-1];m=re.sub(r"^(?:api_[a-z]+(?:_[a-z]+)*_|copilot-)","",m).replace("anthropic.","")
    label=release(m);return "lhtb",path.split("/")[-3].split("__")[0],label,choose([s.get("message") for s in d.get("steps",[]) if s.get("source")=="agent"])

def pareto(job):
    repo,sha,(path,label,theme)=job
    return "pareto",theme,label,[("final",fetch(repo,sha,path).decode("utf-8","ignore"))]

def configured(conf):
    """Listed or other release behind a Pareto Rail configuration name."""
    conf=re.sub(r"^(?:codex|agy|pi)-(?:openrouter-)?","",conf)
    if re.search(r"b20|delegat|budget|cap",conf):return
    m=re.sub(r"-(?:low|medium|high|xhigh|max|sub|none)$","",re.sub(r"-(?:low|medium|high|xhigh|max|sub|none)$","",conf))
    m=re.sub(r"^(gpt-\d)-(\d)-",r"\1.\2-",m);m=re.sub(r"^(kimi-k\d)-(\d)",r"\1.\2",m);m=re.sub(r"^(deepseek-v4)-(1)-",r"\1.\2-",m);m=re.sub(r"^(?=(?:fable|opus|sonnet|haiku)-)","claude-",m)
    return release(m)

def main():
    load=lambda n:json.loads((OUT/(n+".json")).read_text(encoding="utf-8"));found=list(nebius());print("nebius",len(found),flush=True)
    r,s,f=load("dogma");jobs=[(r,s,a) for a in f if a[0].endswith("/trajectory.jsonl")] if len(f[0])>2 else [(r,s,(*a,None)) for a in f if a[0].endswith("/trajectory.jsonl")]
    with ThreadPoolExecutor(12) as p:
        found+=list(p.map(dogma,jobs));print("dogma",len(found),flush=True)
        r,s,f=load("lhtb");runs={}
        for a in sorted((a for a in f if a[0].endswith("/agent/trajectory.json") and a[1]<45_000_000),key=lambda a:ag.h(a[0])):runs.setdefault("/".join(a[0].split("/")[:-3]) if "__" in a[0].split("/")[-3] else a[0].split("/")[-4],[]).append(a)
        conf=lambda a:next((x for x in a[0].split("/") if x.startswith(("terminus-2__","harnessopt"))),"")
        n=Counter();todo=[]
        for a in sorted((a for v in runs.values() for a in v),key=lambda a:ag.h(a[0])):
            n[conf(a)]+=1
            if n[conf(a)]<=46:todo.append((r,s,a))
        found+=list(p.map(lhtb,todo));print("lhtb",len(found),flush=True)
        r,s,f=load("pareto");man=json.loads(fetch(r,s,"rollouts.json"));have={a[0] for a in f};todo=[];skip=Counter()
        for run in man["runs"]:
            label=configured(run["configurationId"])
            if not label:skip[run["configurationId"]]+=1;continue
            todo+=[(r,s,(x,label,run["themeId"])) for x in sorted(have) if x.startswith("runs/"+run["runId"]+"/") and x.endswith("final-message.md")][:1]
        found+=list(p.map(pareto,todo));print("pareto",len(todo),"skipped",dict(skip),flush=True)
    rows=[];c=Counter();seen=set();cap=Counter();split={"nebius":"train","dogma":"train","lhtb":"cal","pareto":"final"}
    for source,group,label,ms in found:
        if not label:c["label"]+=1;continue
        for kind,t in ms:
            t=tidy(t);tok=co.ex.token(t) if t else ""
            if not tok:c["mask "+source]+=1;continue
            if tok in seen:c["duplicate"]+=1;continue
            if len(t)<40:c["short"]+=1;continue
            seen.add(tok);cap[source,label]+=1
            if cap[source,label]>(600 if label in ro.KNOWN else 200):c["capped"]+=1;continue
            rows.append([role(label),split[source],source,source+"/"+group,label,tok,kind,t])
    with gzip.open(TEXT,"wt",encoding="utf-8") as g:
        for r in rows:g.write(json.dumps(r,ensure_ascii=False)+"\n")
    table={s:{k:Counter(r[4] for r in rows if r[2]==s and r[0]==k) for k in ("known","outside","held")} for s in split}
    REPORT.write_text(json.dumps(dict(dropped=c,sources=table),indent=1),encoding="utf-8",newline="\n");print(dict(c));print(json.dumps(table))
if __name__=="__main__":main()
