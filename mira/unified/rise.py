"""RISE Humanities Data Benchmark. Keep only final text, never grader fields or API traces."""
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict,Counter
from urllib.parse import quote
import json,hashlib,re,subprocess,sys
from mira.current.acquire import ROOT,direct,digest,file,save,ensure,staging,get
from mira.diverse.data import arrow,h
from mira.current.data import mask

BASE=ROOT/"data/unified-v1"
REV="cd0dd0c543c6cdd96f6c6d51f4c053dcfafdbe80"
REPO="RISE-UNIBAS/humanities_data_benchmark"
URL="https://raw.githubusercontent.com/"+REPO+"/"+REV+"/results/"
TARGETS=tuple(sorted(file(ROOT/"reports/current-input.json")["studies"]["forms"]["counts"]))
OUT=("grok-4.7","moonshotai/kimi-k3.1-pro")
DEC="gpt-6.3-astra"
BRIDGE="claude-fable-5-2"
TASKS={"business_letters":(2460,18),"fraktur_adverts":(2463,5),"library_cards":(2464,14),
       "medieval_manuscripts":(2465,10),"company_lists":(2467,10),"book_advert_xml":(2468,12),
       "magazine_pages":(2470,10),"general_meeting_minutes":(2471,9)}
DATES="09-16 09-17 09-27 09-29 10-14 10-24 11-16 11-18 11-19 11-20 12-15".split()
PLAN=ROOT/"reports/unified-grid.json"

def verify(b,sha):
    ensure(hashlib.sha1(b"blob "+str(len(b)).encode()+bytes(1)+b).hexdigest()==sha,"git blob")

def metadata():
    direct(BASE).mkdir(exist_ok=True)
    root="https://api.github.com/repos/"+REPO+"/git/trees/"
    def tree(s):
        a=json.loads(get(root+s,24000000))
        ensure(not a["truncated"] and a["sha"]==s.split("?")[0],"tree")
        return a["tree"]
    runs=BASE/"runs.parquet"
    if not runs.exists():
        runs.write_bytes(get("https://raw.githubusercontent.com/"+REPO+"_dataset/700a81e70a1b813223b164ba64b786209c4bb9cc/runs.parquet",281415))
    days=tree(next(r["sha"] for r in tree(REV) if r["path"]=="results"))
    for r in days:
        if r["path"].removeprefix("2026-") in DATES:
            listing=tree(r["sha"]+"?recursive=1")
            save(BASE/(r["path"]+".tree"),{a["path"]:[a["size"],a["sha"]] for a in listing
                 if a["type"]=="blob" and a["mode"]=="100644"})

def schedule():
    pa,pq=arrow()
    b=direct(BASE/"runs.parquet").read_bytes()
    verify(b,"e27dec34b46fee494efdea5eea0719afa524b927")
    meta=pq.read_table(pa.BufferReader(b)).to_pylist()
    trees={"2026-"+s:file(BASE/("2026-"+s+".tree")) for s in DATES}
    models=sorted(set(TARGETS+OUT)-{BRIDGE})
    groups=defaultdict(lambda:defaultdict(dict))
    for day,ts in trees.items():
        for key in ts:
            m=re.fullmatch(r"(T\d+)/request_\1_(.+)\.json",key)
            if m:groups[day][m[1]][m[2]]=key
    result=[]
    for task,(tid,cap) in TASKS.items():
        runs={}
        for r in meta:
            m=r["configured_model"]
            day=str(r["date"])
            if r["benchmark"]!=task or m not in models or day not in trees: continue
            if task=="business_letters" and r["n_requests"]!=57:continue
            rank=(r["prompt_file"]=="prompt_v2.txt",day,r["test_id"])
            if m not in runs or rank>runs[m]:
                runs[m]=rank
        runs[DEC]=(True,"2026-12-15","T"+str(tid))
        ensure(set(runs)==set(models),"missing settings "+task+" "+str(set(models)-set(runs)))
        cells={m:groups[d][t] for m,(_,d,t) in runs.items()}
        common=set.intersection(*(set(a) for a in cells.values()))
        print(task,len(common),flush=True)
        ensure(len(common)>0,"empty grid")
        for key in sorted(common,key=lambda k:h("931/"+k))[:cap]:
            for model,(_,day,test) in sorted(runs.items()):
                name=cells[model][key]
                size,sha=trees[day][name]
                ensure(0<size<1000000 and ".." not in name and "\\" not in name,"scope")
                result.append([task,h(task+"/"+key),model,day+"/"+name,size,sha])
    receipt=dict(revision=REV,rows=len(result),sha=h(json.dumps(result)),bytes=sum(r[4] for r in result),
                 counts=Counter(r[0] for r in result))
    save(PLAN,receipt)
    save(BASE/"plan.json",result)

def fetch(batch):
    # A single bounded HTTPS connection per batch. Every response is framed by its pinned length.
    cmd=["curl.exe","-q","-fsSL","--proto","=https","--max-time","50","--max-filesize","1000000"]
    try:
        buf=subprocess.check_output(cmd+[URL+quote(r[3]) for r in batch],timeout=210)
        ensure(len(buf)==sum(r[4] for r in batch),"length")
    except (subprocess.SubprocessError,ValueError):
        if len(batch)==1:raise
        half=len(batch)//2
        return fetch(batch[:half])+fetch(batch[half:])
    for task,key,m,f,n,sha in batch:
        part,buf=buf[:n],buf[n:]
        verify(part,sha)
        a=json.loads(part)
        ensure(a["model"]==m,"model mismatch "+m+" "+str(a["model"])[:40])
        t=a.get("text")
        valid=mask(t) if isinstance(t,str) else ""
        save(BASE/(sha+".json"),[task,key,m,valid,str(a.get("finish_reason"))[:45]])
    return len(batch)

def plan():
    a=file(BASE/"plan.json")
    ensure(h(json.dumps(a))==file(PLAN)["sha"],"grid")
    return a

def download():
    todo=[r for r in plan() if not direct(BASE/(r[-1]+".json")).exists()]
    print(len(todo),"remaining",flush=True)
    with ThreadPoolExecutor(4) as pool:
        for i,n in enumerate(pool.map(fetch,[todo[i:i+12] for i in range(0,len(todo),12)])):
            if i%10==0:print(i*12+n,flush=True)
    print("verified",len(plan()))

def rows():
    for task,k,m,_,_,sha in plan():
        a=file(direct(BASE/(sha+".json")))
        ensure(a[:3]==[task,k,m],"row")
        yield a
if __name__=="__main__":
    {"metadata":metadata,"schedule":schedule,"download":download}[sys.argv[1]]()
