"""Held-out developer replay under the same 944 gates."""
import sys
from . import evaluate944 as ev, sessions as pi, intake944 as src
from .intake944 import ex, ROOT, file, save, h, ensure, np, digest, features, work, staging, threadpool_limits, ThreadPoolExecutor
from . import fingerprint944 as net

ART=ex.RUN/"sessions945.npz"
INDEX=ROOT/"reports/sources945.json"
REPORT=ROOT/"reports/pi945.json"

def select():
    with ThreadPoolExecutor(4) as pool:groups=list(pool.map(pi.index,pi.PINS))
    allrows=sum(groups,[])
    first=sum([g[:50] for g in groups],[])
    old=list(first)
    def extra(months,cap):
        names={r[2].split("/")[-1] for r in old}
        hashes={r[1] for r in old}
        size=0
        for row in allrows:
            name=row[2].split("/")[-1]
            if name.startswith(months) and name not in names and row[1] not in hashes:
                size+=row[-1]
                if size>cap:break
                names.add(name)
                hashes.add(row[1])
                old.append(row)
    extra(("2026-08","2026-09","2026-10"),300000000)
    extra(("2026-06","2026-07"),200000000)
    ensure(h(pi.json.dumps(old))==file(ROOT/"reports/visible.json")["grid"],"previous")
    old_keys={r[1] for r in old}
    rows=[]
    names=set()
    hashes=set()
    for p,key,url,n in old+allrows:
        name=url.split("/")[-1]
        if name in names or key in hashes:continue
        names.add(name)
        hashes.add(key)
        rows.append(("thomasmustier/"+p+"-sessions",pi.PINS[p],"mit",n,key,src.matched.quote(name,safe="%")))
    from urllib.parse import unquote
    return [(*r[:-1],unquote(r[-1]),r[4] in old_keys) for r in rows]

def fetch(item):
    def parse(data):
        valid=[]
        for r in data:
            m=r.get("message")
            if isinstance(m,dict) and m.get("provider") and m.get("stopReason")=="stop" and m.get("role")=="assistant":
                valid.append(r)
        return src.parse(valid)
    try:return work.download(item[:-1],parse)
    except (OSError,src.subprocess.SubprocessError):return src.Counter(unavailable=1),[]

def collect():
    rows=select()
    total=sum(a[3] for a in rows)
    ensure(len(rows)<=650 and total<=500000000,"size")
    print(len(rows),total,flush=True)
    ids=[]
    ts=[]
    seen=set()
    index=[]
    with ThreadPoolExecutor(4) as pool:
        for i,(audit,a) in enumerate(pool.map(fetch,rows)):
            k,rev,lic,n,key,_,old=rows[i]
            start=len(ids)
            for tier,m,t in a:
                token=ex.token(t)
                if token in seen:continue
                seen.add(token)
                ids.append(("prior" if old else "new",k,key,tier,m,token))
                ts.append(t)
            index.append([k,rev,lic,n,key,old,len(ids)-start,bool(audit["unavailable"])])
            if i%100==0:print(i,len(ids),flush=True)
    x=features(ts)
    base=ex.Unified().scores(ts)["mean"]
    if not ART.exists():
        with staging(ART) as tmp:
            with tmp.open("wb") as f:np.savez_compressed(f,ids=np.asarray(ids),x=x,base=base)
    with np.load(ART,allow_pickle=False) as a:
        np.testing.assert_array_equal(a["ids"],ids)
        np.testing.assert_array_equal(a["x"],x)
        np.testing.assert_allclose(a["base"],base)
    meta=dict(index=index,sha=digest(ART))
    if INDEX.exists():ensure(file(INDEX)==meta,"replay")
    else:save(INDEX,meta)
    print(len(ts))

def evaluate():
    splits,_,_=ev.data()
    skip={t for ids,x in splits.values() for t in ids[:,5]}
    with np.load(src.BANK,allow_pickle=False) as a:skip.update(a["ids"][:,5])
    meta=file(net.META)
    ensure(digest(net.ART)==meta["sha"] and digest(ART)==file(INDEX)["sha"],"pins")
    with np.load(net.ART,allow_pickle=False) as a:p=dict(a)
    with np.load(ART,allow_pickle=False) as a:ids,x,base=a["ids"],a["x"],a["base"]
    keep=~np.isin(ids[:,5],list(skip))
    out=dict(overlap=int((~keep).sum()))
    for k in ("new","prior","all"):
        ix=keep.copy()
        if k!="all":ix&=ids[:,0]==k
        if not ix.any():continue
        scores,aux,cos=net.predict(x[ix],p)
        scores["original"]=base[ix]
        r=out[k]=ev.summary(ids[ix],scores,aux,cos,meta["cuts"]|{"original":0})
        print(k,r["known"],r["outside"],[(m,r[m]["correct"],r[m]["kept"],r[m]["hits"],r[m]["accepted_outside"]) for m in scores])
    if REPORT.exists():ensure(file(REPORT)==out,"replay")
    else:save(REPORT,out)

if __name__=="__main__":
    net.torch.set_num_threads(1)
    with threadpool_limits(1):work.guarded({"collect":collect,"evaluate":evaluate}[sys.argv[1]])
