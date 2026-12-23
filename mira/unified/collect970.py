"""Agent replies for study 970. Embodied First Exam is read only with --final, for testing only. Text stays local."""
import gzip,io,json,re,sys,time,urllib.request
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
from . import collect966 as c6,collect969 as c9,roster962 as ro
from .collect965 import ROOT,ag,co
OUT=ROOT/"data/agent970";SKIP={"gpt-5.6-luna","qwen3.8-27b"}
path=lambda which:OUT/(which+"970.jsonl.gz")
load=lambda n:json.loads((OUT/(n+".json")).read_text(encoding="utf-8"))
sys.path.insert(0,str(ROOT/"data/pilot11-reader"))

class Remote(io.RawIOBase):
    """Seekable reads over HTTP ranges, so only the needed columns are fetched."""
    def __init__(s,url,n):s.url,s.n,s.p=url,n,0
    def seekable(s):return True
    def readable(s):return True
    def tell(s):return s.p
    def seek(s,o,w=0):s.p=(0,s.p,s.n)[w]+o;return s.p
    def read(s,k=-1):
        k=s.n-s.p if k<0 else min(k,s.n-s.p)
        if k<=0:return b""
        for j in range(8):
            try:
                with urllib.request.urlopen(urllib.request.Request(s.url,headers={"User-Agent":"research-client","Range":f"bytes={s.p}-{s.p+k-1}"}),timeout=90) as r:b=r.read(k)
                if len(b)==k:s.p+=k;return b
            except OSError:pass
            time.sleep(5*(j+1))
        raise OSError("range read failed")

def longtail():
    import pyarrow.parquet as pq
    d=load("longtail")
    for p,n in d["files"]:
        if not p.endswith(".parquet"):continue
        f=OUT/("lt-"+p.split("__")[-1])
        if not f.exists():
            r=Remote(f"https://huggingface.co/datasets/{d['id']}/resolve/{d['sha']}/{p}",n);t=f.with_suffix(".tmp")
            with open(t,"wb") as o:
                while r.p<n:o.write(r.read(16_000_000))
            t.replace(f)
        label=re.sub(r"-(?:high|max|xhigh|thinking)\.parquet$","",p.split("__")[-1]);label={"claude-opus-5.5":"claude-opus-5-5","deepseek-v4.1-flash":"deepseek-v4.1-flash-1017"}.get(label,label)
        if label in SKIP or c6.role(label)=="held":continue
        rows=[r for b in pq.ParquetFile(f).iter_batches(64,columns=["trajectory_id","instance_id","trajectory"]) for r in b.to_pylist()];rows.sort(key=lambda r:ag.h("970/"+r["trajectory_id"]))
        for r in rows[:300 if label in ro.KNOWN else 100]:
            ev=json.loads(r["trajectory"]).get("events") or [];close=[e.get("content") for e in ev if e.get("type")=="final_message"]
            yield "longtail",r["instance_id"],label,c6.choose([e.get("content") for e in ev if e.get("type")=="assistant_message"],close[-1] if close else None)

def claw(job):
    repo,sha,p=job;conf=p.split("/")[1].removeprefix("openclaw-").removesuffix("-thinking");ms=[]
    label=None if conf=="qwen3.8-max" else conf.replace("4.8","4-8") if conf.startswith("claude") else conf
    for r in c6.lines(c6.fetch(repo,sha,p)):
        m=r.get("message")
        if r.get("type")=="message" and isinstance(m,dict) and m.get("role")=="assistant":
            c=m.get("content");ms.append("\n".join(a["text"] for a in c if a.get("type")=="text" and a.get("text")) if isinstance(c,list) else c)
    return "claw",p.split("/")[-1][:-6],label,c6.choose(ms)

def plan():
    """Files of the final source: per harness and model, up to 12, new task families first."""
    d=load("efe");g=defaultdict(list)
    for p,n in d["files"]:
        m=re.match(r"data/[^/]+/([^/]+)/(antigravity|claude_code|codex|deepseek|xdof[^-]*)-(.+?)-(?:default|minimal|low|medium|high|xhigh|max)-\d{5}",p)
        if m:g[m[2],m[3]].append((m[1],p,n))
    out=[]
    for (h,m),fs in sorted(g.items()):
        fs.sort(key=lambda a:ag.h("970/"+a[1]));seen=Counter();order=[]
        for a in fs:order.append((seen[a[0]],a));seen[a[0]]+=1
        out+=[(d["id"],d["sha"],h,m,*a) for _,a in sorted(order,key=lambda q:q[0])[:12]]
    return out

def efe(job):
    import pyarrow.parquet as pq
    repo,sha,h,m,suite,p,n=job;out=[];q=pq.ParquetFile(Remote(f"https://huggingface.co/datasets/{repo}/resolve/{sha}/{p}",n));j=int(ag.h("970/"+p)[:8],16)%q.num_row_groups
    label={"deepseek-v4.1-flash":"deepseek-v4.1-flash-undated","kimi-3.1-pro":"kimi-k3.1-pro"}.get(m) or c6.release(m)
    for r in q.read_row_group(j,columns=["messages","window_index","parent_uid","episode_id"]).to_pylist():
        if r["window_index"] or r["parent_uid"]:continue
        ms=["\n".join(c["text"] for c in a.get("content") or [] if c.get("type")=="text" and c.get("text")) for a in r["messages"] if a["role"]=="assistant"]
        out.append(("efe/"+h,suite,label,c6.choose(ms)))
    return out

def main():
    final="--final" in sys.argv;c=Counter()
    with ThreadPoolExecutor(8) as pool:
        if final:
            jobs=plan();print(len(jobs),"files",Counter(j[2:4] for j in jobs),flush=True);found=[r for a in pool.map(efe,jobs) for r in a]
        else:
            d=load("claw");found=list(pool.map(claw,[(d["id"],d["sha"],p) for p,_ in d["files"] if p.startswith("traces/")]));print("claw",len(found),flush=True);found+=list(longtail())
    from .bank965 import texts as t5
    from .bank966 import texts as t6
    seen={r[5] for r in t5()}|{r[5] for r in t6()}|{json.loads(l)[5] for w in ("cal","final") for l in gzip.open(c9.path(w),"rt",encoding="utf-8")};rows=[]
    if not final:
        for l in gzip.open(c9.path("final"),"rt",encoding="utf-8"):
            r=json.loads(l)
            if r[0]!="held" and r[4]!="qwen3.8-max-undated":rows.append([r[0],"train",*r[2:]])
    for source,group,label,ms in found:
        if not label:c["label"]+=1;continue
        for kind,t in ms:
            t=c6.tidy(t);tok=co.ex.token(t) if t else ""
            if not tok:c["mask"]+=1;continue
            if len(t)<40:c["short"]+=1;continue
            if tok in seen:c["duplicate"]+=1;continue
            seen.add(tok);rows.append([c6.role(label),"final" if final else "train" if source=="longtail" else "cal",source,source+"/"+group,label,tok,kind,t])
    for s in {r[1] for r in rows}:
        with gzip.open(path(s),"wt",encoding="utf-8") as g:
            for r in rows:
                if r[1]==s:g.write(json.dumps(r,ensure_ascii=False)+"\n")
    table={s:Counter(r[4] for r in rows if r[2]==s) for s in sorted({r[2] for r in rows})}
    (ROOT/f"reports/collect970{'-final' if final else ''}.json").write_text(json.dumps(dict(dropped=c,sources=table),indent=1),encoding="utf-8",newline="\n");print(dict(c),json.dumps(table))
if __name__=="__main__":main()
