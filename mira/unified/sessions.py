"""One-author external evaluation. Never store developer messages or traces."""
import hashlib,re,sys
from .expand import get,quote,verify,ThreadPoolExecutor
from .transfer import ex,panels,model,screen,np,threadpool_limits,Counter,defaultdict,h,ensure,ROOT,file,save,TARGETS,family,json
from mira.current.data import mask
PINS=dict(l.split() for l in """pi-for-excel c56d6623ec2f558737ad804dd9f36163dbd0860d
pi-mono c69a50cb9b94463768ae94eda88d946c5d0be937
pi-extensions d72eff68eac647517921989b250bb0b9475e2968
economist-tui 4677c01face70c24a104c85dd5bb2f42052e46b0
pine-of-glass 6a335bccb1b5558ed48f11af5f3bd6c36ab4aa87
pi-session-hud 30c913878e1090972daa8b80d04d71bf21e33615
codex-computer-use-mcp d68cdd44ef0939f30d3e2de21caaf9783651f20f
pi-auto-compact 01dd15a1dba7c1d5c1e932736ecbbac841f2dcc3
pinet 687928bb07eb417a048a90a4e4e9a93cd2683ec7
pi-queue-steer ed8b99c81570649fa67dca0bd7ed1cad88c13006""".splitlines())
RESULT=ROOT/"reports/transfer-sessions.json"
BAD=re.compile(r"@|https?://|secret|password|api.?key|bearer|token|redact|traceback|<think|/users/|/home/|\\users\\|~~~|"+chr(96)*3+r"|[a-z0-9_-]{35}",re.I)

def index(p):
    repo="thomasmustier/"+p+"-sessions/"
    base="https://huggingface.co/datasets/"+repo+"resolve/"+PINS[p]+"/"
    card=get(base+"README.md",30000)
    ensure(b"license: mit" in card and b"Every session" in card,"review")
    t=json.loads(get("https://huggingface.co/api/datasets/"+repo+"tree/"+PINS[p]+"?recursive=true",1000000))
    items=[]
    for a in t:
        f=a["path"]
        if f.endswith(".jsonl") and f!="manifest.jsonl" and 0<a["size"]<5000000:
            ensure("/" not in f and ".." not in f and "\\" not in f,"file")
            items.append((p,a.get("lfs",a)["oid"],base+quote(f),a["size"]))
    return sorted(items,key=lambda x:h(x[1]))

def answer(m):
    name=m.get("model")
    if name not in TARGETS:return "other",""
    if m.get("provider") not in (("openai","openai-codex"),("anthropic",),("google",))[family(name)]:return "provider",""
    if m.get("stopReason")!="stop":return "nonstop",""
    parts=m.get("content")
    if not isinstance(parts,list) or not all(a.get("type")=="text" for a in parts):return "mixed",""
    s="\n".join(a["text"] for a in parts)
    t="" if BAD.search(s) else mask(s)
    return ("valid" if t else "excluded"),t

def read(row):
    p,key,url,n=row
    b=get(url,n)
    ensure(len(b)==n,"size")
    if len(key)==64:ensure(hashlib.sha256(b).hexdigest()==key,"lfs")
    else:verify(b,key)
    counts=defaultdict(Counter)
    a=[]
    for l in b.splitlines():
        m=json.loads(l).get("message") or {}
        if m.get("role")!="assistant":continue
        reason,t=answer(m)
        name=m["model"] if reason!="other" else "other"
        counts[name][reason]+=1
        if t:a.append((p,key,name,t))
    return counts,a

def summarize(a,z,keep,f):
    sessions=defaultdict(list)
    for row,v in zip(a,z):sessions[row[1]].append(v)
    return dict(n=len(a),sessions=len(sessions),correct=z.sum(0).tolist(),
        session_mean=np.mean([np.mean(v,0) for v in sessions.values()],0).tolist(),
        accepted=int(keep.sum()),family_correct_accepted=int((keep&f).sum()))

def main(follow=False):
    result_path=RESULT.with_name("transfer-later.json") if follow else RESULT
    train,_,_,counts=panels()
    seen={ex.token(r.text) for b in train.values() for r in b}
    audit=defaultdict(Counter)
    a=[]
    with ThreadPoolExecutor(4) as pool:
        panels_by_project=list(pool.map(index,PINS))
        items=sum([b[:50] for b in panels_by_project],[])
        while sum(r[-1] for r in items)>350000000:items.pop()
        if follow:
            ensure(h(json.dumps(items))==file(RESULT)["grid"],"first snapshot")
            used={r[1] for r in items}
            names={r[2].split("/")[-1] for r in items}
            later=[]
            for r in sum(panels_by_project,[]):
                name=r[2].split("/")[-1]
                if r[1] not in used and name not in names and name.startswith(("2026-08","2026-09","2026-10")):
                    later.append(r)
                    names.add(name)
                    used.add(r[1])
            while sum(r[-1] for r in later)>300000000:later.pop()
            for c,b in pool.map(read,items):
                seen.update(ex.token(row[-1]) for row in b)
            items=later
        print(len(items),sum(r[-1] for r in items),flush=True)
        for i,(c,b) in enumerate(pool.map(read,items)):
            for m in c:audit[m].update(c[m])
            for row in b:
                k=ex.token(row[-1])
                if k in seen:audit[row[2]]["duplicate"]+=1
                else:a.append(row)
                seen.add(k)
            if i%40==0:print(i,len(a),flush=True)
    ensure(a,"empty")
    ts=[r[-1] for r in a]
    y=np.array([TARGETS.index(r[2]) for r in a])
    z=np.column_stack([net.scores(ts)["mean"].argmax(1)==y for net in (ex.Unified(),model(train,counts))])
    old,_=screen.restore()
    pars=screen.load(file(screen.REPORT))
    params=screen.reload(file(screen.RESULT))
    batches=[screen.extract(old,pars,ts[i:i+96]) for i in range(0,len(ts),96)]
    d,p,s,*_=[np.concatenate(l) for l in zip(*batches)]
    keep=screen.membership(d,s,params)>=params["cut"]
    f=p==np.array([family(r[2]) for r in a])
    by={}
    for j in np.unique(y):
        ix=y==j
        by[TARGETS[j]]=summarize([r for r,b in zip(a,ix) if b],z[ix],keep[ix],f[ix])
    result=dict(pins=PINS,grid=h(json.dumps(items)),files=len(items),filtering=audit,
        projects={p:Counter(r[2] for r in a if r[0]==p) for p in PINS},by=by,total=summarize(a,z,keep,f))
    print(result["total"],list(by))
    if result_path.exists():ensure(result==file(result_path),"replay")
    else:save(result_path,result)
if __name__=="__main__":
    try:
        with threadpool_limits(1):main("--later" in sys.argv)
    except Exception as exc:
        print(type(exc).__name__,[tb.lineno for tb in __import__("traceback").extract_tb(exc.__traceback__)])
        sys.exit(1)
