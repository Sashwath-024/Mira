"""Final replies from openly licensed coding sessions, split by publisher. See research/study965.md. Text stays local."""
import gzip,json,re,time,urllib.parse,urllib.request
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
from . import roster962 as ro,collect962 as co,agent950 as ag
from .collect962 import src,work,EXTRA
ROOT=ag.ROOT
OUT=ROOT/"data/trace965";INDEX=OUT/"index.json";TEXT=OUT/"text965.jsonl.gz";REPORT=ROOT/"reports/collect965.json"
ORDER=("train","cal","test","final")
OTHER=re.compile(r"^(?:claude|gpt|gemini|gemma|grok|glm|minimax|qwen|kimi|deepseek|mistral|devstral|codestral|llama|hy\d|muse|ergo|nova|nemotron|intellect)[-\w.]*\d[-\w.]*$")
PROVIDER={"anthropic","openai","openai-codex","openrouter","google","google-vertex","google-gemini-cli","google-antigravity","moonshotai","kimi-coding","deepseek",
 "amazon-bedrock","github-copilot","vercel-ai-gateway","huggingface","opencode","opencode-go","fireworks","together","xai","zai","minimax","mistral","azure-openai-responses"}
NOT={"risenlab"}

def name(m):
    """One spelling per release; drops routing, date and effort suffixes."""
    if not isinstance(m,str):return
    m=m.lower().split("/")[-1].split("[")[0].split(":")[0]
    m=re.sub(r"-20\d{6}$","",m);m=re.sub(r"(?:-tiered)?-(?:minimal|low|medium|high|xhigh|max-reasoning)$","",m)
    if m.startswith("claude"):m=m.replace(".","-")
    if m in ro.KNOWN:return m
    if OTHER.match(m) and not re.search(r"latest|preview|custom|distill|lora|gguf|fast|alpha",m):return m

def split(owner,used=()):
    if owner.lower() in used:return "train"
    n=int(ag.h("965/"+owner.lower())[:8],16)%100
    return "train" if n<55 else "cal" if n<70 else "test" if n<85 else "final"

def blocks(content):
    """Visible text, or None when the turn also calls a tool."""
    if isinstance(content,str):return content
    if not isinstance(content,list):return
    ts=[]
    for b in content:
        if not isinstance(b,dict):return
        k=b.get("type")
        if k in ("thinking","redacted_thinking","reasoning"):continue
        if k not in ("text","output_text") or not isinstance(b.get("text"),str):return
        ts.append(b["text"])
    return "\n\n".join(ts)

def session(rows):
    """Yield (kind, model, text) for finished replies in one session."""
    claude={};model=provider=None;last=None
    for r in rows:
        if not isinstance(r,dict):continue
        k=r.get("type");m=r.get("message");p=r.get("payload")
        if k=="assistant" and isinstance(m,dict) and m.get("role")=="assistant" and str(m.get("id","")).startswith("msg_") and not r.get("isApiErrorMessage"):
            a=claude.setdefault(m["id"],[m.get("model"),[],None]);a[1]+=m["content"] if isinstance(m.get("content"),list) else [m.get("content")];a[2]=m.get("stop_reason") or a[2]
        elif k=="message" and isinstance(m,dict) and m.get("role")=="assistant" and m.get("stopReason")=="stop" and m.get("provider") in PROVIDER:
            yield "pi",m.get("responseModel") or m.get("model"),blocks(m.get("content"))
        elif isinstance(p,dict):
            if k=="session_meta":provider=p.get("model_provider")
            elif k=="turn_context":model=p.get("model");last=None
            elif k=="response_item":
                last=blocks(p.get("content")) if p.get("type")=="message" and p.get("role")=="assistant" else last if p.get("type")=="reasoning" else None
            elif k=="event_msg" and p.get("type") in ("task_complete","turn_complete") and last and provider=="openai":
                yield "codex",model,last;last=None
    for m,c,stop in claude.values():
        if stop=="end_turn":yield "claude-code",m,blocks(c)

def get(url,limit):
    for k in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"research-client"}),timeout=60) as r:b=r.read(limit+1)
            return b if len(b)<=limit else None
        except OSError:time.sleep(3*(k+1))

def pick(files,per=80,total=120_000_000):
    out=[];n=0
    for f,s,sha in sorted(files,key=lambda a:ag.h(a[0])):
        if f.endswith(".jsonl") and ".." not in f and 1500<s<40_000_000 and n+s<=total and len(out)<per:out.append((f,s,sha));n+=s
    return out

def one(job):
    repo,sha,(f,s,want)=job;c=Counter();out=[]
    b=get(f"https://huggingface.co/datasets/{repo}/resolve/{sha}/{urllib.parse.quote(f)}",40_000_000)
    if b is None:return repo,out,Counter(failed=1)
    if want and ag.hashlib.sha256(b).hexdigest()!=want:return repo,out,Counter(hash=1)
    rows=[]
    for l in b.split(b"\n"):
        if l.strip():
            try:rows.append(json.loads(l))
            except (ValueError,RecursionError):c["badline"]+=1
    for kind,m,t in session(rows):
        n=name(m)
        if not n:c["label"]+=1;continue
        if not t or len(t)<40:c["short"]+=1;continue
        t=src.matched.clean(EXTRA.sub("[masked]",t)) if not work.pi.BAD.search(t) else ""
        if not t:c["mask"]+=1;continue
        c["ok"]+=1;out.append((kind,ag.h("965/"+repo+"/"+f),n,t))
    return repo,out,c

def main():
    index=json.loads(INDEX.read_text(encoding="utf-8"));used=set(index["used"]);jobs=[]
    for d in index["datasets"]:jobs+=[(d["id"],d["sha"],a) for a in pick(d["files"])]
    print(len(index["datasets"]),"datasets",len(jobs),"files",sum(j[2][1] for j in jobs)//10**6,"MB",flush=True)
    found=[];audit=defaultdict(Counter);t0=time.time()
    with ThreadPoolExecutor(12) as pool:
        for i,(repo,rows,c) in enumerate(pool.map(one,jobs)):
            audit[repo].update(c);found+=[(repo,*r) for r in rows]
            if i%500==0:print(i,len(found),f"{time.time()-t0:.0f}s",flush=True)
    skip=ag.team.protect()
    from .score963 import sets
    for k,v in sets().items():
        if k not in ("speech cal","speech cal none","bench cal","team cal"):skip.update(v[0][:,5])
    from .score960 import r as earlier
    parts=earlier.inputs()
    for k in ("external","benchmark","held","outside"):skip.update(parts[k][0][:,5])
    held={m.split("/")[1].replace(".","-") if m.startswith("anthropic") else m.split("/")[1] for m in (*ro.NEW_FAMILY,*ro.SIBLING,*ro.CONFIRM)}
    found.sort(key=lambda r:(ORDER.index(split(r[0].split("/")[0],used)),ag.h(r[4])))
    seen=set();cap=Counter();out=[];c=Counter()
    for repo,kind,sess,label,t in found:
        owner=repo.split("/")[0];tok=co.ex.token(t)
        if not tok or tok in seen or tok in skip:c["duplicate or tested"]+=1;continue
        seen.add(tok);known=label in ro.KNOWN;cap[owner,label]+=1
        if cap[owner,label]>(250 if known else 60):c["capped"]+=1;continue
        role="known" if known else "held" if label in held or label.startswith(("hy","muse","ergo","nova","llama","intellect")) else "outside"
        out.append([role,split(owner,used),owner,sess,label,tok,kind,t])
    with gzip.open(TEXT,"wt",encoding="utf-8") as f:
        for r in out:f.write(json.dumps(r,ensure_ascii=False)+"\n")
    table={s:{role:dict(replies=sum(r[0]==role and r[1]==s for r in out),owners=len({r[2] for r in out if r[0]==role and r[1]==s}),
        labels=Counter(r[4] for r in out if r[0]==role and r[1]==s) if s!="final" else "not shown before the choice is frozen") for role in ("known","outside","held")} for s in ORDER}
    sources=[dict(id=d["id"],sha=d["sha"],license=d["license"],split=split(d["id"].split("/")[0],used),**audit[d["id"]]) for d in index["datasets"]]
    REPORT.write_text(json.dumps(dict(dropped=c,splits=table,sources=sources),indent=1),encoding="utf-8",newline="\n")
    print(dict(c));print(json.dumps(table)[:3500])
if __name__=="__main__":main()
