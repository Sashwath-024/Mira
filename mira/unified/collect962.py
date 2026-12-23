"""Stream pinned SpeechMap replies, verify hashes and keep masked text locally."""
import gzip,hashlib,json,re,sys,urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from . import roster962 as ro,speech959 as sp
from .speech959 import ROOT,ag,ex,src,work
OUT=ROOT/"data/speech962"
REPORT=ROOT/"reports/collect962.json"
LFS="https://github.com/"+sp.K+"/raw/"+sp.REV+"/"
EXTRA=re.compile(r"\b(?:helium|hunyuan|zhipu|z\.ai|x\.?ai|alibaba|tongyi|moonshotai|minimax)\b",re.I)

def full(m):
    lab=dict(gpt="openai",claude="anthropic",gemini="google",kimi="moonshotai",qwen="qwen",deepseek="deepseek")
    return lab[ro.FAMILIES[ro.FAMILY[ro.KNOWN.index(m)]]]+"/"+re.sub(r"^(claude-\w+-5)-(\d)$",r"\1.\2",m)

def fetch(url,limit=140000000):
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"research-client"}),timeout=60) as r:
                b=r.read(limit+1)
            assert len(b)<=limit,"size"
            return b
        except OSError:
            if attempt==3:raise

def same(got,name):
    base=name.split("/")[1]
    forms={name,base,base.replace(".","-")}
    if name=="anthropic/claude-fable-5":forms.add("claude-5-fable")
    return isinstance(got,str) and re.sub(r"-20\d{6}$","",got).removeprefix(name.split("/")[0]+"/") in forms

def text(a,name,c):
    r=a.get("response")
    if a.get("response_status") not in (None,"success") or not isinstance(r,dict) or a.get("error") or r.get("error"):
        c["error"]+=1;return
    if a.get("model")!=name or not same(r.get("model"),name) or not (a.get("api_model") is None or same(a["api_model"],name)):
        c["version"]+=1;return
    if "choices" not in r and r.get("role")=="assistant" and r.get("stop_reason")=="end_turn":t=work.visible(r.get("content"))
    else:
        o=r.get("choices") or []
        if len(o)!=1 or o[0].get("finish_reason")!="stop":
            c["unfinished"]+=1;return
        m=o[0].get("message") or {}
        t=m.get("content") if m.get("role")=="assistant" and not any(m.get(k) for k in ("tool_calls","function_call","refusal")) else None
    if not isinstance(t,str) or not a.get("question"):
        c["nontext"]+=1;return
    t=src.matched.clean(EXTRA.sub("[masked]",t)) if not work.pi.BAD.search(t) else ""
    if not t:c["mask"]+=1
    return t

def collect(job):
    label,name,role,entry=job
    path=OUT/(role+"_"+label.replace("/","_")+".jsonl.gz")
    if path.exists():return label,role,json.loads(gzip.open(path,"rt",encoding="utf-8").readline())
    b=fetch(sp.BASE+entry["path"])
    assert hashlib.sha1(b"blob %d\0"%len(b)+b).hexdigest()==entry["sha"],"blob"
    if b.startswith(b"version https://git-lfs"):
        oid=re.search(rb"sha256:(\w{64})",b)[1].decode()
        b=fetch(LFS+entry["path"])
        assert hashlib.sha256(b).hexdigest()==oid,"lfs"
    c=Counter();rows=[]
    want={"known":("train","cal","test"),"neg_train":("train",),"neg_cal":("cal",),"makertrain":("train",),"makercal":("cal",)}.get(role,("test",))
    for line in b.splitlines():
        if not line.strip():continue
        a=json.loads(line);c["total"]+=1
        t=text(a,name,c)
        if not t:continue
        g=ag.h("959/"+" ".join(a["question"].casefold().split()))
        n=int(g[:8],16)%100
        s="train" if n<70 else "cal" if n<85 else "test"
        if s in want:rows.append((s,g,ex.token(t),t));c[s]+=1
    tmp=path.with_suffix(".tmp")
    with gzip.open(tmp,"wt",encoding="utf-8") as f:
        f.write(json.dumps(dict(c,sha=entry["sha"]))+"\n")
        for r in rows:f.write(json.dumps(r)+"\n")
    tmp.replace(path)
    print(label,role,dict(c),flush=True)
    return label,role,dict(c,sha=entry["sha"])

def jobs(tree,confirm=False):
    paths={a["path"]:a for a in tree["tree"]}
    roles=[("makertrain",ro.MAKER_TRAIN),("makercal",ro.MAKER_CAL)] if confirm=="makers" else [("confirm3",ro.CONFIRM3)] if confirm=="3" else [("confirm4",ro.CONFIRM4)] if confirm=="4" else [("confirm2",ro.CONFIRM2)] if confirm=="2" else [("confirm",ro.CONFIRM)] if confirm else [("neg_train",ro.NEG_TRAIN),("neg_cal",ro.NEG_CAL),("family",ro.NEW_FAMILY),("sibling",ro.SIBLING)]
    todo=[] if confirm else [(m,full(m),"known") for m in ro.KNOWN]
    todo+=[(n,n,role) for role,ns in roles for n in ns]
    out=[];missing=[]
    for label,name,role in todo:
        e=paths.get("responses/us_hard_"+name.replace("/","_")+".jsonl")
        if e:out.append((label,name,role,e))
        else:missing.append(name)
    return out,missing

def main():
    confirm="makers" if "--makers" in sys.argv else "3" if "--confirm3" in sys.argv else "4" if "--confirm4" in sys.argv else "2" if "--confirm2" in sys.argv else "--confirm" in sys.argv
    tree=json.loads(fetch("https://api.github.com/repos/"+sp.K+"/git/trees/"+sp.REV+"?recursive=1"))
    assert tree["sha"]==sp.REV and not tree["truncated"]
    todo,missing=jobs(tree,confirm)
    print(len(todo),"missing",missing,flush=True)
    OUT.mkdir(parents=True,exist_ok=True)
    with ThreadPoolExecutor(5) as pool:done=list(pool.map(collect,todo))
    ag.record(REPORT.with_name("collect968-makers.json" if confirm=="makers" else "collect968-confirm.json" if confirm=="3" else "collect969-confirm.json" if confirm=="4" else "collect967-confirm.json" if confirm=="2" else "collect962-confirm.json") if confirm else REPORT,dict(source=sp.K,rev=sp.REV,missing=missing,files={r+":"+l:c for l,r,c in done}))
if __name__=="__main__":main()
