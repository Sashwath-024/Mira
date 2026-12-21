"""Separate turn-level model context from assistant-labeled controlled results."""
import hashlib,json,re
from urllib.parse import quote
from . import work,refit
from .pair import np,PAIR,softmax,xlogy,expit,direct,threadpool_limits,ex,ROOT,TARGETS,file,save,ensure,digest,h
from .survey import HF,hf,get
from .visible import MARKER,pi
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
SOURCE="cfahlgren1/oneshot-3d-bench-traces"
REV="bca8ef924ed3718adb881367457459478c5d7df0"
REPORT=ROOT/"reports/matched938.json"
OUT=("hy4","deepseek-v4-1-flash","inkling-2-mini","inkling-2-small","minimax-m3-1-flash","kimi-k3-1-pro")
def clean(s):
    if not isinstance(s,str) or not s.strip() or len(s)>32768 or MARKER.search(s):return ""
    s=re.sub(r"(?:https?://|[A-Za-z]:[\\/]|/)[^\s]+","[path]",s)
    if re.search(r"@|api.?key|bearer |password|redacted|secret|[a-z0-9_-]{45}",s,re.I):return ""
    return pi.mask(re.sub(r"\b(?:inkling|hy4|miniMax|codex|anthropic|openai|google)\b","[masked]",s,flags=re.I))

def codex(data,revised=False):
    ctx=set()
    starts=[]
    final=[]
    ends=[]
    usage=[]
    provider=set()
    for i,r in enumerate(data):
        k=r.get("type")
        a=r.get("payload") or {}
        if not isinstance(a,dict):continue
        t=a.get("turn_id")
        if k=="session_meta":provider.add(a.get("model_provider"))
        if k=="turn_context":
            ctx.add((t,a.get("model")))
            if final and not revised:return None
        if k=="token_usage_record":usage.append((i,t))
        if k=="event_msg":
            if a.get("type") in ("turn_aborted","error","retry","model_reroute","model_switch"):return None
            if a.get("type")=="task_started":starts.append((i,t))
            if a.get("type")=="task_complete":ends.append((i,t,a.get("last_agent_message")))
        if k=="response_item" and a.get("role")=="assistant" and a.get("phase")=="final_answer":
            if a.get("status") not in (None,"completed"):return None
            b=a.get("content",[])
            if len(b)!=1 or b[0].get("type")!="output_text":return None
            final.append((i,b[0].get("text")))
    if revised and len(ends)==1 and final:
        last=ends[0][2]
        if final[-1][1]!=last or sum(s==last for _,s in final)!=1:return None
        final=final[-1:]
    if not (len(ctx)==len(final)==len(starts)==len(ends)==len(provider)==1 and usage):return None
    t,m=next(iter(ctx))
    j,s=final[0]
    if not t or not isinstance(m,str) or not m.startswith("gpt-") or m not in TARGETS:return None
    if not next(iter(provider)) in ("openai","openai_token_sharing","openai-codex"):return None
    if not (starts[0][1]==ends[0][1]==t and starts[0][0]<j<usage[-1][0]<ends[0][0]):return None
    if any(u!=t for _,u in usage) or not s or ends[0][2]!=s:return None
    return m,clean(s)

def norm(label):
    return label.split("/")[-1].lower().replace(".","-")

def assistant(data,client):
    labels=set()
    candidates=[]
    for i,r in enumerate(data):
        m=r.get("message")
        if not isinstance(m,dict) or m.get("role")!="assistant" or r.get("isSidechain"):continue
        if r.get("isApiErrorMessage"):return None
        if not m.get("model"):return None
        label=norm(m["model"])
        labels.add(label)
        if r.get("requestedModel") and norm(r["requestedModel"])!=label:return None
        reason=m.get("stopReason") if client=="pi" else m.get("stop_reason")
        if reason not in ("stop","end_turn"):continue
        if m.get("toolCalls") or m.get("tool_calls"):return None
        s=work.visible(m.get("content"))
        if s:candidates.append((label,clean(s)))
    if len(labels)==len(candidates)==1:return candidates[0]

def parse(item,revised=False):
    path,n,key=item
    try:
        b=get(HF+"datasets/"+SOURCE+"/resolve/"+REV+"/"+quote(path),n)
        ensure(len(b)==n,"size")
        if len(key)==64:ensure(hashlib.sha256(b).hexdigest()==key,"lfs")
        else:pi.verify(b,key)
        task,client,stem=path.split("/")
        name=stem.removesuffix(".jsonl")
        if client=="claude-code":name="claude-"+name
        expected=next(m for m in TARGETS+OUT if norm(m)==name)
        it=(json.loads(line) for line in b.splitlines() if line.strip())
        if revised and client=="claude-code":
            it=filter(lambda x:x.get("type")=="assistant",it)
        r=codex(it,revised) if client=="codex" else assistant(it,client)
        if not r:return task,client,expected,"ambiguous",""
        if norm(r[0])!=name:return task,client,expected,"label",""
        return task,client,expected,"valid" if r[1] else "filtered",r[1]
    except (AttributeError,KeyError,TypeError,StopIteration,json.JSONDecodeError):
        return path.split("/")[0],path.split("/")[1],"invalid","schema",""

def predict(ts):
    meta=file(refit.REPORT)
    ensure(digest(refit.ART)==meta["sha"],"weights")
    base=softmax(ex.Unified().scores(ts)["mean"],axis=1)
    logits=[]
    with np.load(direct(refit.ART),allow_pickle=False) as a:
        for k in ("word","char"):
            vec=ex.features(k).set_params(vocabulary=json.loads(a[k+"vocab"].tobytes()))
            vec.fit(["initialization"])
            vec.idf_=a[k+"idf"]
            logits.append(vec.transform(ts)@a[k+"coef"]+a[k+"bias"])
    q=expit(np.mean(logits,axis=0))
    full=base.copy()
    full[:,PAIR]=base[:,PAIR].sum(1,keepdims=True)*np.column_stack([1-q,q])
    return dict(original=base,full=full)

def developer(revised=False):
    skip=set(file(ROOT/"reports/work935.json")["projects"])
    for tier in ("linked","collapsed"):skip.update(file(ROOT/"reports/linked937.json")[tier]["by"])
    seen=set()
    items=[]
    size=0
    ensure(digest(work.SURVEY)==work.PIN,"survey")
    for k,v,l,names,files in file(work.SURVEY):
        if k in skip or not re.search("neurips|repro",k,re.I):continue
        for path,n,key in files:
            if key in seen or size+n>(550000000 if revised else 250000000):continue
            if (revised and n>100000) or re.search("rollout|codex|openai",path,re.I) or any(m.startswith("gpt-") for m in names):
                seen.add(key)
                items.append([k,v,l,n,key,path])
                size+=n
    def read(item):
        def project(data):
            r=codex(data,revised)
            return Counter(),[r] if r and r[1] else []
        return work.download(item,project)
    by={}
    hashes=set()
    with ThreadPoolExecutor(3) as pool:
        for item,(_,a) in zip(items,pool.map(read,items)):
            for m,s in a:
                if ex.token(s) not in hashes:by.setdefault(item[0],Counter())[m]+=1
                hashes.add(ex.token(s))
    return dict(files=len(items),sources=by,grid=h(json.dumps([r[:5] for r in items])))

def main(revised=False):
    path=REPORT.with_name("matched938b.json") if revised else REPORT
    rows=hf("/"+SOURCE+"/tree/"+REV+"?recursive=true")
    items=[(r["path"],r["size"],r.get("lfs",r)["oid"]) for r in rows if r["path"].endswith(".jsonl")]
    ensure(len(items)==30 and sum(a[1] for a in items)<740000000 and all(0<n<85000000 and ".." not in k for k,n,d in items),"scope")
    records=[]
    previous=[]
    if revised:
        first=file(REPORT)
        ensure(first["grid"]==h(json.dumps(items)),"replay")
        for item,row in zip(items,first["rows"]):
            if row["status"]=="ambiguous" and row["client"]!="pi":continue
            previous.append(row)
        items=[a for a,b in zip(items,first["rows"]) if b["status"]=="ambiguous" and b["client"]!="pi"]
        ensure(sum(a[1] for a in items)<400000000,"retry budget")
    with ThreadPoolExecutor(2) as pool:
        for i,r in enumerate(pool.map(lambda x:parse(x,revised),items)):
            records.append(r)
            if i%5==0:print(i,Counter(x[3] for x in records),flush=True)
    ensure(all(r[2]!="invalid" for r in records),"schema")
    result=dict(source=SOURCE,revision=REV,grid=h(json.dumps(items)),rows=previous)
    if revised:result["parent"]=digest(REPORT)
    scores=predict([r[-1] for r in records])
    meta=file(refit.REPORT)["pi"]
    for i,(t,c,m,status,s) in enumerate(records):
        entry=dict(task=t,client=c,expected=m,status=status)
        if s:
            for k,z in scores.items():
                a=z[i]
                entry[k]=dict(correct=TARGETS[a.argmax()]==m,maximum=bool(a.max()>=meta[k]["maximum"]["cut"]),
                              entropy=bool(xlogy(a,a).sum()>=meta[k]["entropy"]["cut"]))
        result["rows"].append(entry)
    print(Counter((x[1],x[3]) for x in records),flush=True)
    ensure(len(result["rows"])==30,"attempts")
    result["developer"]=developer(revised)
    print(result["developer"])
    if path.exists():ensure(file(path)==result,"replay")
    else:save(path,result)
if __name__=="__main__":
    import sys
    with threadpool_limits(1):work.guarded(lambda:main("--revised" in sys.argv))
