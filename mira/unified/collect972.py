"""Final replies for study 972: Roller WildClawBench and Efflora Android Bench. Text stays local."""
import gzip,json
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import Pool
import numpy as np
from . import collect966 as c6
from .collect965 import ROOT,ag,co
from .collect963 import job
OUT=ROOT/"data/agent972";TEXT=OUT/"final972.jsonl.gz";BANK=OUT/"bankfinal.npz"
load=lambda n:json.loads((OUT/(n+".json")).read_text(encoding="utf-8"))
HARNESS=("claude-code","codex","deepseek","opencode")

def roller(job_):
    repo,sha,p,h,m=job_;out=[]
    rs=[r for r in c6.lines(c6.fetch(repo,sha,p)) if r.get("messages")];rs.sort(key=lambda r:ag.h("972/"+r["sample"]+str(r["run_index"])))
    for r in rs[:40]:
        ms=r["messages"];ms=json.loads(ms) if isinstance(ms,str) else ms
        out.append(("roller/"+h,r["task_id"],m,c6.choose([a.get("content") for a in ms if a["role"]=="assistant" and isinstance(a.get("content"),str)])))
    return out

def android(job_):
    repo,sha,p,h,m=job_;r=json.loads(c6.fetch(repo,sha,p))
    return [("android/"+h,p.split("/")[4].split("__")[0],m,c6.choose([s.get("message") for s in r.get("steps",[]) if s.get("source")=="agent" and isinstance(s.get("message"),str)]))]

def main():
    a,b=load("roller"),load("android");J=[]
    for p,_ in a["files"]:
        h=next((h for h in HARNESS if p.startswith(f"data/{h}-")),None)
        if h:J.append((roller,(a["id"],a["sha"],p,h,p[len(f"data/{h}-"):-6])))
    g=defaultdict(list)
    for p in b["files"]:
        if p.endswith("agent/trajectory.json"):g[p.split("/")[2]].append(p)
    for k,ps in g.items():
        h,m=k.split("__")
        for p in sorted(ps,key=lambda p:ag.h("972/"+p))[:40]:J.append((android,(b["id"],b["sha"],p,h,{"qwen3.8-max":"qwen3.8-max-undated"}.get(m,m))))
    with ThreadPoolExecutor(6) as pool:found=[r for x in pool.map(lambda j:j[0](j[1]),J) for r in x]
    from .bank965 import texts as t5
    from .bank966 import texts as t6
    from . import bank970
    seen={r[5] for r in t5()}|{r[5] for r in t6()}|{r[5] for w in ("train","cal") for r in bank970.rows(w)};c=Counter();R=[]
    for s,task,m,ms in found:
        c["runs"]+=1
        for kind,t in ms:
            t=c6.tidy(t);tok=co.ex.token(t) if t else ""
            if not tok or len(t)<40:c["short or masked"]+=1;continue
            if tok in seen:c["duplicate"]+=1;continue
            seen.add(tok);R.append([c6.role(m),"final",task,s,m,tok,kind,t])
    with gzip.open(TEXT,"wt",encoding="utf-8") as f:
        for r in R:f.write(json.dumps(r,ensure_ascii=False)+"\n")
    ts=[r[7] for r in R]
    with Pool(6) as pool:x=np.vstack(pool.map(job,[ts[i:i+256] for i in range(0,len(ts),256)]))
    np.savez_compressed(BANK,ids=np.asarray([r[:7] for r in R]),x=x)
    n={" ".join(k):v for k,v in sorted(Counter((r[3],r[4]) for r in R).items())};zh=float(np.mean([sum("\u4e00"<=q<="\u9fff" for q in t)/len(t)>.2 for t in ts]))
    (ROOT/"reports/collect972.json").write_text(json.dumps(dict(counts=c,replies=n,mostly_chinese=round(zh,3)),indent=1),encoding="utf-8",newline="\n");print(dict(c),n,"mostly Chinese",round(zh,3))

def read():
    with np.load(BANK,allow_pickle=False) as a:ids,x=a["ids"],a["x"]
    ts=[json.loads(l)[7] for l in gzip.open(TEXT,"rt",encoding="utf-8")]
    return {n:(ids[m],x[m].astype(np.float32),[t for t,k in zip(ts,m) if k]) for n in ("roller","android") for m in [np.char.startswith(ids[:,3],n)]}
if __name__=="__main__":main()
