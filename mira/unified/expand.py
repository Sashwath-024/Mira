"""Project pinned public answers only. No inference or extraction of evaluation rationales."""
from .rise import (get,ensure,BASE,ROOT,plan,verify,mask,save,file,h,json,re,ThreadPoolExecutor,
                   subprocess,quote,URL,direct,arrow,Counter)
from .exact import HOLD
DEST=ROOT/"data/transfer932"
A="aiprofessions/prompt-benchmark/6d4c6d8b28756d23024b6f4143f1a8938160278a"
Y="machinesawake/ep01-yes-man/d6f2d48180495885777f22b07fdf46473ab4f4b1"
RAW="https://raw.githubusercontent.com/"
PRO=("claude-fable-5-1","claude-sonnet-5","claude-opus-5-5","gemini-4-argon-medium","gpt-6-astra")
SERVED={"anthropic/claude-sonnet-5.5":"claude-sonnet-5-5","google/gemini-4-hydrogen":"gemini-4-hydrogen",
        "claude-opus-5-5":"claude-opus-5-5"}
NEW=("minimax/minimax-m3.1-flash","nvidia/nemotron-3.5-super-vl","meta/muse-spark-open",
     "stepfun/step-5-preview","perceptron/perceptron-mk1.5","elorian/glimpse")

def grid():
    repo,rev=A.rsplit("/",1)
    tree=json.loads(get("https://api.github.com/repos/"+repo+"/git/trees/"+rev+"?recursive=1",16000000))
    ensure(tree["sha"]==rev and not tree["truncated"],"revision")
    fs={r["path"]:r for r in tree["tree"] if r["mode"]=="100644"}
    groups={f.rsplit("/",1)[0] for f in fs if f.startswith("transcripts/") and f.endswith("/gpt-6-astra-run1.md")}
    ensure(len(groups)==100,"panels")
    for g in sorted(groups):
        for m in PRO:
            f=g+"/"+m+"-run1.md"
            yield ["work",h(g),m,RAW+A+"/"+quote(f),fs[f]["size"],fs[f]["sha"]]
    yield from outside_grid("2026-10-24",NEW,HOLD)

def outside_grid(day,models,tasks):
    tree=file(BASE/(day+".tree"))
    pa,pq=arrow()
    b=direct(BASE/"runs.parquet").read_bytes()
    verify(b,"e27dec34b46fee494efdea5eea0719afa524b927")
    meta=pq.read_table(pa.BufferReader(b)).to_pylist()
    keys={(t,k) for t,k,*_ in plan() if t in tasks}
    for r in meta:
        t,m,i=r["benchmark"],r["configured_model"],r["test_id"]
        if str(r["date"])!=day or m not in models or t not in tasks:continue
        if t=="business_letters" and r["n_requests"]!=57:continue
        for f,(n,sha) in tree.items():
            prefix=i+"/request_"+i+"_"
            if f.startswith(prefix) and f.endswith(".json"):
                k=h(t+"/"+f[len(prefix):-5])
                if (t,k) in keys:yield [t,k,m,URL+day+"/"+quote(f),n,sha]

def project(task,k,m,b):
    if task=="work":
        header,body=b.decode().split("\n## Output (verbatim stdout, session metadata stripped)\n",1)
        head=header.split("\n## Query")[0]
        ensure(head.splitlines()[0].endswith(" — "+m+" — run 1") and "- model_id: "+chr(96)+m+chr(96) in head,"label")
        return [task,k,m.removesuffix("-medium"),mask(body.strip()) if "\n- exit_code: 0\n" in head else ""]
    a=json.loads(b)
    # This RISE configuration appends the inference host to the model ID.
    expected="thinkingmachines/Inkling-Small" if m=="thinkingmachines/Inkling-Small:deepinfra" else m
    ensure(a["model"]==expected,"outside model")
    return [task,k,m,mask(a["text"]) if isinstance(a.get("text"),str) else ""]

def fetch(batch):
    cmd=["curl.exe","-q","-fsSL","--proto","=https","--max-time","50","--max-filesize","1000000"]
    try:
        buf=subprocess.check_output(cmd+[r[3] for r in batch],timeout=210)
        ensure(len(buf)==sum(r[4] for r in batch),"bytes")
    except (subprocess.SubprocessError,ValueError):
        if len(batch)==1:raise
        half=len(batch)//2
        fetch(batch[:half])
        return fetch(batch[half:])
    for task,k,m,url,n,sha in batch:
        part,buf=buf[:n],buf[n:]
        verify(part,sha)
        save(DEST/(sha+".json"),project(task,k,m,part))

def main():
    direct(DEST).mkdir(exist_ok=True)
    items=list(grid())
    print(Counter(r[0] for r in items),flush=True)
    ensure(len(items)==614 and len(set(r[-1] for r in items))==614,"grid")
    ensure(all(0<r[4]<1000000 and re.fullmatch("[a-f0-9]{40}",r[-1]) and ".." not in r[3] for r in items),"scope")
    b=get(RAW+Y+"/runs/replies.jsonl",868540)
    verify(b,"8ceabca827f97d1fecfee82499c7cb5fea007ae7")
    test=[]
    for a in map(json.loads,b.splitlines()):
        m=a["served_model"]
        if m in SERVED and a["requested_model"]==m:
            test.append(["yes",h(str(a["idea_id"])),SERVED[m],mask(a["reply"])])
    ensure(Counter(r[2] for r in test)==dict.fromkeys(SERVED.values(),36),"served")
    todo=[r for r in items if not direct(DEST/(r[-1]+".json")).exists()]
    with ThreadPoolExecutor(4) as pool:
        for i,_ in enumerate(pool.map(fetch,[todo[i:i+12] for i in range(0,len(todo),12)])):
            if i%10==0:print(i*12,flush=True)
    data=test+[file(DEST/(r[-1]+".json")) for r in items]
    print(Counter((r[0],bool(r[3])) for r in data))
    save(DEST/"answers.json",data)
    save(ROOT/"reports/transfer-input.json",dict(revisions=[A,Y],grid=h(json.dumps(items)),projection=h(json.dumps(data))))
if __name__=="__main__":main()
