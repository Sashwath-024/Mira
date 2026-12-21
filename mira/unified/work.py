"""Replayable research sessions. Never persist or log messages or paths."""
from collections import Counter,defaultdict
import sys,traceback,hashlib,re,json
from urllib.parse import quote
from concurrent.futures import ThreadPoolExecutor
from .survey import BASE,HF,get,hf
from .visible import MARKER,OLDER,pi
from .transfer import ROOT,ensure,save,file,digest,h,ex,TARGETS
SURVEY=BASE/"survey.json"
INDEX=ROOT/"reports/work935-index.json"
PIN="e3f435866b64b9ee25a9ca188167d8ac6a14114e2e2e70b3f2566394a28a0c31"

def replay_index():
    """Recover paths from pinned trees if the local discovery cache was retired."""
    ensure(digest(INDEX)=="f869c632067949e39dcbA906d06048a959fb4d044b922f6e0640c337f10529e3".lower(),"index")
    items=file(INDEX)
    def tree(pair):
        k,v=pair
        entries=hf("/"+k+"/tree/"+v+"?recursive=true")
        return {(a.get("lfs",a)["oid"],a["size"]):a["path"] for a in entries
                if a["path"].endswith(".jsonl") and ".." not in a["path"]}
    pairs=sorted({(k,v) for k,v,*_ in items})
    with ThreadPoolExecutor(4) as pool:
        paths=dict(zip(pairs,pool.map(tree,pairs)))
    return [[k,v,l,n,key,paths[k,v][key,n]] for k,v,l,n,key in items]

def select():
    if not SURVEY.exists():return replay_index()
    ensure(digest(SURVEY)==PIN,"survey")
    candidates=[]
    for k,v,lic,names,files in file(SURVEY):
        if not re.search("repro|neurips|advjudge-2512|drifting-2602|regt-2608|iaf-table5",k,re.I):continue
        for rank,(p,n,key) in enumerate(sorted(files,key=lambda x:-x[1])):
            candidates.append((rank,not bool(names),k,v,lic,n,key,p))
    rows=[]
    used=set()
    size=0
    for _,_,k,v,lic,n,key,p in sorted(candidates):
        if key in used or size+n>500000000 or len(rows)>=400:continue
        used.add(key)
        rows.append([k,v,lic,n,key,p])
        size+=n
    return rows

def release(name):
    if not isinstance(name,str):return
    prefix,_,m=name.rpartition("/")
    if prefix and not m.startswith({"anthropic":"claude-","openai":"gpt-","google":"gemini-"}.get(prefix,"!")):return
    m={"gemini-4-neon-high":"gemini-4-neon","claude-opus-5.5":"claude-opus-5-5","claude-sonnet-5.5":"claude-sonnet-5-5"}.get(m,m)
    if m in TARGETS or (OLDER.fullmatch(m) and "latest" not in m and "preview" not in m):return m

def visible(content):
    if isinstance(content,str):return content
    if not isinstance(content,list):return
    texts=[]
    for b in content:
        if not isinstance(b,dict):return
        if b.get("type") in ("thinking","redacted_thinking"):continue
        if b.get("type","text")!="text" or not isinstance(b.get("text"),str):return
        texts.append(b["text"])
    if len(texts)==1:return texts[0]

def extract(data):
    stop=set()
    calls=set()
    for r in data:
        e=r.get("event")
        if isinstance(e,dict):
            if e.get("finish",{}).get("reason")=="FINISH_REASON_STOP" and r.get("turn_id"):stop.add(r["turn_id"])
            if "tool_call" in e:calls.add(e.get("model_response_id"))
    counts=Counter()
    rows=[]
    for r in data:
        e=r.get("event")
        if isinstance(e,dict):
            m=e.get("message") or {}
            if m.get("role")!="MESSAGE_ROLE_ASSISTANT":continue
            metadata=e.get("provider_metadata_json") or "{}"
            if not isinstance(metadata,str):continue
            label=json.loads(metadata).get("providerModelId")
            kind="lor"
            complete=r.get("turn_id") in stop and bool(e.get("model_response_id")) and e.get("model_response_id") not in calls
        else:
            m=r.get("message") or {}
            if not isinstance(m,dict) or m.get("role")!="assistant":
                if r.get("role")=="assistant":counts["unsupported"]+=1
                continue
            label=m.get("model")
            reason=m.get("stop_reason") or m.get("stopReason") or m.get("finish_reason")
            kind="stop" if reason else "unspecified"
            complete=(not reason or reason in ("end_turn","stop","STOP")) and not any(m.get(k) for k in ("toolCalls","tool_calls","function_call","toolCall"))
            if r.get("isSidechain") or r.get("isApiErrorMessage"):complete=False
            if r.get("requestedModel") and release(r["requestedModel"])!=release(label):complete=False
        name=release(label)
        if not name:counts["unverified"]+=1;continue
        if not complete:counts["tool_or_incomplete"]+=1;continue
        s=visible(m.get("content"))
        if not s or MARKER.search(s) or pi.BAD.search(s):counts["nontext_or_filtered"]+=1;continue
        t=pi.mask(s)
        if not t:counts["mask"]+=1;continue
        rows.append((kind,name,t))
    return counts,rows

def download(item,parser=extract):
    k,v,lic,n,key,p=item
    ensure(re.fullmatch(r"[\w.-]+/[\w.-]+",k) and re.fullmatch("[a-f0-9]{40}",v) and 0<n<=16000000 and ".." not in p,"scope")
    b=get(HF+"datasets/"+k+"/resolve/"+v+"/"+quote(p),n)
    ensure(len(b)==n,"length")
    if len(key)==64:ensure(hashlib.sha256(b).hexdigest()==key,"lfs")
    else:pi.verify(b,key)
    try:
        data=[json.loads(l) for l in b.splitlines() if l.strip()]
        return parser(data)
    except (ValueError,AttributeError,TypeError,KeyError,RecursionError):
        return Counter(incompatible_file=1),[]

def collect(train):
    items=select()
    index=[[k,v,lic,n,key] for k,v,lic,n,key,p in items]
    if INDEX.exists():ensure(file(INDEX)==index,"manifest")
    else:save(INDEX,index)
    seen={ex.token(r.text) for a in train.values() for r in a}
    audit=Counter()
    rows=[]
    print(len(items),sum(r[3] for r in items),flush=True)
    with ThreadPoolExecutor(4) as pool:
        for i,(c,a) in enumerate(pool.map(download,items)):
            audit.update(c)
            k,v,lic,n,key,p=items[i]
            for kind,name,t in a:
                tok=ex.token(t)
                if tok in seen:audit["duplicate"]+=1;continue
                seen.add(tok)
                rows.append((k,key,kind,name,t))
            if i%40==0:print(i,len(rows),flush=True)
    return rows,audit

def guarded(fn):
    try:fn()
    except Exception as exc:
        print(type(exc).__name__,[t.lineno for t in traceback.extract_tb(exc.__traceback__)])
        sys.exit(1)
