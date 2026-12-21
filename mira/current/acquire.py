"""Bounded pinned text downloads. No execution, archives, credentials or API inference."""
from mira.diverse.intake import ROOT,get,json,direct,staging,save,ensure,digest,file,hashlib,ThreadPoolExecutor
import sys
BASE=ROOT/"data/current-v1"
SOURCES={
 "background":"tatsu-lab/alpaca_eval/cd543a149df89434d8a54582c0151c0b945c3d20",
 "forms":"column-tax/tax-calc-bench/abd2749c0a431d7fe8ca7c82f8caa492fada48dd",
 "science":"deathes/singularity-gate/30513345333940c92be5a9ffcda1a522f8b6c833",
 "choice":"poofeth/llm-stock-self-bias/fd1297008a0662818dc0bac23558fcef87425347",
 "writing":"HybridAIOne/hermes3000-writing-benchmark/d2566c5ba0bfc76e1a8001a7c734043815e39bd2",
 "essay":"DeseretBenchDev/DeseretBench/53acf3a788726d2849a0469f678a27524b2fd64d"}
def select(k,f):
    if k=="background":
        return f in ("results/gemma-2b-it/model_outputs.json","results/gemma-7b-it/model_outputs.json")
    if k=="forms":
        return f in ("CANARY.txt","LICENSE") or (f.startswith("tax_calc_bench/ty25/results/") and
               f.endswith("/model_completed_return_high_1.md") and
               f.split("/")[5].startswith(("gpt-6","gemini-4-","claude-opus-5","claude-sonnet-5","claude-haiku-5","claude-fable-5")))
    if k=="science":
        return f in ("data/responses.jsonl","README.md","LICENSE-DATA.md")
    if k=="essay":
        return f in ("LICENSE-DATA","runs/v0_1/open_responses.jsonl","runs/claude_new_open/open_responses.jsonl")
    if k=="choice":
        return f=="LICENSE" or f.startswith("data/raw_responses") and f.endswith(".jsonl")
    return f=="LICENSE-DATA.md" or (f.startswith(("results/2026-10-18-v1-final/generations/","results/2026-12-10-v1-neon/generations/")) and f.endswith(".json"))

def fetch(k):
    repo,rev=SOURCES[k].rsplit("/",1)
    d=json.loads(get(f"https://api.github.com/repos/{repo}/git/trees/{rev}?recursive=1",30000000))
    ensure(d["sha"]==rev and (not d["truncated"] or k=="forms"),"git")
    items=[a for a in d["tree"] if select(k,a["path"])]
    if k=="forms":
        # The recursive listing truncates. Take only complete 20-model panels.
        from collections import Counter
        groups=Counter(a["path"].split("/")[3] for a in items if "/" in a["path"])
        keep=sorted(g for g,n in groups.items() if n==20)[:10]
        ensure(keep,"no full panel")
        items=[a for a in items if "/" not in a["path"] or a["path"].split("/")[3] in keep]
    ensure(1<len(items)<400 and sum(a["size"] for a in items)<20000000,"scope")
    def download(a):
        f,n,oid=a["path"],a["size"],a["sha"]
        ensure(a["mode"]=="100644" and 0<n<11000000 and f.isascii() and ".." not in f,"file")
        dst=direct(BASE/(k+"-"+oid+".raw"))
        b=dst.read_bytes() if dst.exists() else get("https://raw.githubusercontent.com/"+SOURCES[k]+"/"+f,n)
        ensure(len(b)==n and hashlib.sha1(b"blob "+str(n).encode()+bytes(1)+b).hexdigest()==oid,"pin")
        if not dst.exists():
            with staging(dst) as t:
                t.write_bytes(b)
        return f,[oid,digest(dst)]
    items.sort(key=lambda a:(a["path"]!="CANARY.txt",a["path"].endswith(".jsonl")))
    if k=="forms":
        ensure(items[0]["path"]=="CANARY.txt","canary")
        download(items[0])
    with ThreadPoolExecutor(5) as pool:
        manifest=dict(pool.map(download,items))
    save(BASE/(k+".json"),manifest)
    print(k,len(items),sum(a["size"] for a in items),flush=True)
def items(k):
    for name,(oid,sha) in file(BASE/(k+".json")).items():
        if name.endswith((".jsonl",".json","_high_1.md")):
            path=direct(BASE/(k+"-"+oid+".raw"))
            ensure(digest(path)==sha,"data")
            yield name,path
if __name__=="__main__":
    direct(BASE).mkdir(exist_ok=True)
    for k in sys.argv[1:]:
        fetch(k)
