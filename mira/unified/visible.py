"""External descriptive comparison. Source records live only in process memory."""
import re,sys,traceback,hashlib,json
from scipy.special import softmax
from sklearn.metrics import roc_auc_score
from . import sessions as pi
from .transfer import ex,model,panels,ROOT,ensure,h,file,save,TARGETS,Counter,np,threadpool_limits,family
REPORT=ROOT/"reports/visible.json"
OLDER=re.compile(r"(?:gpt-[45](?:[.-][a-z0-9]+)*|claude-(?:opus|sonnet|haiku)-4(?:-\d+)*|gemini-[23](?:[.-][a-z0-9]+)*)")
MARKER=re.compile(r"<\s*/?\s*(?:think|analysis|reasoning|thought)|<\||^\s*(?:thinking|analysis|reasoning)\s*:",re.I|re.M)

def project(m):
    name=m.get("model") or ""
    if m.get("role")!="assistant" or m.get("stopReason")!="stop":return
    if name not in TARGETS and not OLDER.fullmatch(name):return
    if "latest" in name or "preview" in name:return
    if m.get("provider") not in (("openai","openai-codex"),("anthropic",),("google",))[family(name)]:return
    parts=m.get("content")
    if not isinstance(parts,list) or not all(a.get("type") in ("text","thinking") for a in parts):return
    visible=[a["text"] for a in parts if a["type"]=="text"]
    if len(visible)!=1:return
    s=visible[0]
    if MARKER.search(s) or pi.BAD.search(s):return
    t=pi.mask(s)
    if t:return name,t,len(parts)>1

def read(row):
    p,k,url,n=row
    b=pi.get(url,n)
    ensure(len(b)==n,"length")
    if len(k)==64:ensure(hashlib.sha256(b).hexdigest()==k,"LFS")
    else:pi.verify(b,k)
    prior=[]
    candidates=[]
    for line in b.splitlines():
        m=json.loads(line).get("message") or {}
        if m.get("role")!="assistant":continue
        _,t=pi.answer(m)
        if t:prior.append(ex.token(t))
        v=project(m)
        if v:candidates.append((p,k,*v))
    return prior,candidates

def sample(train):
    seen={ex.token(r.text) for b in train.values() for r in b}
    old=set()
    pending=[]
    with pi.ThreadPoolExecutor(4) as pool:
        groups=list(pool.map(pi.index,pi.PINS))
        first=sum([g[:50] for g in groups],[])
        ensure(h(json.dumps(first))==file(pi.RESULT)["grid"],"first")
        names={a[2].split("/")[-1] for a in first}
        used={a[1] for a in first}
        def rest(months,cap):
            out=[]
            size=0
            for r in sum(groups,[]):
                name=r[2].split("/")[-1]
                if name.startswith(months) and name not in names and r[1] not in used:
                    size+=r[3]
                    if size>cap:break
                    names.add(name)
                    used.add(r[1])
                    out.append(r)
            return out
        later=rest(("2026-08","2026-09","2026-10"),300000000)
        ensure(h(json.dumps(later))==file(pi.RESULT.with_name("transfer-later.json"))["grid"],"later")
        extra=rest(("2026-06","2026-07"),200000000)
        items=first+later+extra
        print("files",len(items),flush=True)
        for i,(prefixes,a) in enumerate(pool.map(read,items)):
            if i<len(first)+len(later):
                if set(prefixes)-seen:old.add(items[i][1])
                seen.update(prefixes)
            pending.extend(a)
            if i%80==0:print(i,flush=True)
    ensure(len(old)==12,"prior sessions")
    rows=[]
    for row in pending:
        key=ex.token(row[3])
        if key not in seen:rows.append(row)
        seen.add(key)
    return rows,old,dict(files=len(items),grid=h(json.dumps(items)),additional=len(extra),candidates=len(pending),unique=len(rows))

def scores(z,y,keys):
    known=y>=0
    outside=~known
    v=z.max(1)
    correct=z.argmax(1)==y
    result=dict(known=int(known.sum()),outside=int(outside.sum()),correct=int(correct.sum()))
    if not known.any():return result
    groups=set(keys[known])
    result.update(sessions=len(groups),session_mean=float(np.mean([correct[known&(keys==k)].mean() for k in groups])))
    if outside.any():result["auc"]=float(roc_auc_score(known,v))
    n=int(.6*known.sum())
    take=v>=np.sort(v[known])[-n] if n else np.zeros(len(v),bool)
    result.update(retained=int((take&known).sum()),hits=int((take&correct).sum()),false_accepts=int((take&outside).sum()))
    return result

def main():
    train,_,_,counts=panels()
    rows,old,out=sample(train)
    names=[r[2] for r in rows]
    ts=[r[3] for r in rows]
    y=np.array([TARGETS.index(m) if m in TARGETS else -1 for m in names])
    keys=np.array([r[1] for r in rows])
    seen=np.array([k in old for k in keys])
    out.update(labels=Counter(names),mixed=Counter(r[2] for r in rows if r[4]),sessions=len(set(keys)))
    ensure(ex.ART.exists() and pi.ROOT.joinpath("reports/transfer-model.json").is_file(),"frozen models")
    base,new=[softmax(net.scores(ts)["mean"],axis=1) for net in (ex.Unified(),model(train,counts))]
    splits={"total":np.ones(len(y),bool),"prior_sessions":seen,"other_sessions":~seen}
    for j,label in enumerate(["GPT","Claude","Gemini"]):
        splits[label]=np.array([family(m)==j for m in names])
    for name,sel in splits.items():
        if not sel.any():continue
        out[name]={k:scores(z[sel],y[sel],keys[sel]) for k,z in (("frozen",base),("expanded",new),("mean",(base+new)/2))}
    print(out["total"])
    if REPORT.exists():ensure(file(REPORT)==out,"replay")
    else:save(REPORT,out)
if __name__=="__main__":
    try:
        with threadpool_limits(1):main()
    except Exception as exc:
        print(type(exc).__name__,[t.lineno for t in traceback.extract_tb(exc.__traceback__)])
        sys.exit(1)
