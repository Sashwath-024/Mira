"""Agent replies for study 969. ProgramBench Pro is read only with --final. Text stays local."""
import gzip,json,re,sys,zlib
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from . import collect966 as c6,roster962 as ro
from .collect965 import ROOT,ag,co
OUT=ROOT/"data/agent969";COMPANIES=("OpenAI","Anthropic","Google","Moonshot","Alibaba","DeepSeek")
path=lambda which:OUT/(which+"969.jsonl.gz")

def company(label):
    """Index of the listed company behind a release, 6 for any other."""
    s=str(label).lower().split("/")[-1].split("_")[-1]
    if re.search(r"nemotron|chimera|distill|r1-1776|mai-ds",s):return 6
    for j,p in enumerate((r"gpt|chatgpt|o[134](?:-|$)|codex",r"claude",r"gemini|gemma",r"kimi",r"qwen|qwq",r"deepseek")):
        if re.match(p,s):return j
    return 6

def tau_label(m):
    m=re.sub(r"_sierra_.*$","",m);m=re.sub(r"-none$","",m)
    if m.startswith("claude"):return m
    m=re.sub(r"(\d)-(\d)",r"\1.\2",m);return None if m=="qwen3.8-max" else m

def nebius():
    """Runs on instances that study 966 never read into training."""
    sys.path.insert(0,str(ROOT/"data/pilot11-reader"))
    import pyarrow.parquet as pq
    from .bank966 import texts
    used={r[2].split("/",1)[1] for r in texts() if r[3]=="nebius"};n=Counter()
    for p in sorted(c6.OUT.glob("neb-*.parquet"),key=lambda p:ag.h("969/"+p.name)):
        for b in pq.ParquetFile(p).iter_batches(64,columns=["model","instance_id","trajectory"]):
            for r in b.to_pylist():
                if r["instance_id"] in used:continue
                label=c6.release(r["model"] if not r["model"].startswith("fable") else "claude-"+r["model"])
                if not label or c6.role(label)=="held" or n[label]>=(150 if label in ro.KNOWN else 40):continue
                n[label]+=1;ev=json.loads(r["trajectory"]).get("events") or [];close=[e.get("content") for e in ev if e.get("type")=="final_message"]
                yield "nebcal",r["instance_id"],label,c6.choose([e.get("content") for e in ev if e.get("type")=="assistant_message"],close[-1] if close else None)

def tau(job):
    try:r=json.loads(c6.fetch(*job))
    except ValueError:return "tau","",None,[]
    ms=[m.get("text") for m in r["messages"] if m.get("role")=="assistant" and m.get("text")]
    return "tau",r["task_id"],tau_label(r["model"]),[a for a in c6.choose(ms) if a[0]=="step"]

def program(job):
    repo,sha,p=job;conf=p.split("/")[1].split("__")[0];task=p.split("/")[-1].split("__")[0];d=zlib.decompressobj(31)
    rows=c6.lines(d.decompress(c6.fetch(repo,sha,p),80_000_000))
    ms=[r.get("text") for r in rows if r.get("kind")=="assistant" and r.get("content_type")!="thinking"]
    return "program",task,"qwen3.8-max-undated" if conf=="qwen3.8-max" else conf,c6.choose(ms)

def main():
    final="--final" in sys.argv;load=lambda n:json.loads((OUT/(n+".json")).read_text(encoding="utf-8"))
    with ThreadPoolExecutor(12) as pool:
        if final:d=load("program");found=list(pool.map(program,[(d["id"],d["sha"],s["rfilename"]) for s in d["siblings"] if s["rfilename"].endswith(".jsonl.gz")]))
        else:
            d=load("tau");runs=sorted((s["rfilename"] for s in d["siblings"] if s["rfilename"].startswith("runs/")),key=ag.h)[:1600]
            found=list(pool.map(tau,[(d["id"],d["sha"],p) for p in runs]));print("tau",len(found),flush=True);found+=list(nebius())
    from .bank965 import texts as t5
    from .bank966 import texts as t6
    seen={r[5] for r in t5()}|{r[5] for r in t6()};c=Counter();rows=[]
    for source,group,label,ms in found:
        if not label:c["label"]+=1;continue
        for kind,t in ms:
            t=c6.tidy(t);tok=co.ex.token(t) if t else ""
            if not tok:c["mask"]+=1;continue
            if len(t)<40:c["short"]+=1;continue
            if tok in seen:c["duplicate"]+=1;continue
            seen.add(tok);rows.append([c6.role(label),"final" if final else "cal",source,source+"/"+group,label,tok,kind,t])
    with gzip.open(path("final" if final else "cal"),"wt",encoding="utf-8") as g:
        for r in rows:g.write(json.dumps(r,ensure_ascii=False)+"\n")
    table={s:Counter(r[4] for r in rows if r[2]==s) for s in sorted({r[2] for r in rows})}
    (ROOT/f"reports/collect969{'-final' if final else ''}.json").write_text(json.dumps(dict(dropped=c,sources=table),indent=1),encoding="utf-8",newline="\n");print(dict(c),json.dumps(table))
if __name__=="__main__":main()
