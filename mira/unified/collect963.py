"""Second publisher: BullshitBench replies, MIT. Same masks and roster as study 962."""
import gzip,hashlib,json,re,sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from . import roster962 as ro
from .collect962 import fetch,same,full,EXTRA,ROOT,ag,ex,src,work
K="petergpt/bullshit-benchmark"
REV="ba6807088f70af5dd8db6596aec3a42797ee905b"
BASE="https://raw.githubusercontent.com/"+K+"/"+REV+"/"
RAW=ROOT/"data/bench963"

def rows(version):
    RAW.mkdir(parents=True,exist_ok=True)
    root="data/v2/latest/" if version=="v2" else "data/latest/"
    manifest=json.loads(fetch(BASE+root+"manifest.json"))
    def one(p):
        path=RAW/p.rsplit("/",1)[1]
        want=re.search("sha256-(\\w{64})",p)[1]
        if not path.exists():
            b=fetch(BASE+p)
            assert hashlib.sha256(b).hexdigest()==want,"hash"
            path.write_bytes(b)
        return [json.loads(l) for l in path.read_bytes().splitlines() if l.strip()]
    with ThreadPoolExecutor(5) as pool:
        for part in pool.map(one,manifest["sources"]["responses_files"]):yield from part
DROP=re.compile(r"-pro$|^(?:qwen3\.8-max|gpt-6-\w+-pro)$|alpha|:free$|:thinking$")
HELD={m.split("/")[1] for m in (*ro.NEW_FAMILY,*ro.SIBLING,*ro.CONFIRM)}|{"claude-opus-4.8"}

def label(model_id):
    org,name=model_id.split("/",1)
    if org in ("stealth","openrouter") or DROP.search(name) and not name.startswith(("kimi","deepseek","gemini")):return
    k=name.replace(".","-") if name.startswith("claude") else name
    return k if k in ro.KNOWN else name

def held(name,org):
    return name in HELD or org in ("meta","amazon","tencent","prime-intellect")

def build():
    ids=[];ts=[];c=Counter();seen=set()
    order=[]
    for v in ("v2","v1"):
        for a in rows(v):
            name=label(a["model_id"])
            if not name:c["excluded"]+=1;continue
            if a.get("status")!="ok" or a.get("response_finish_reason") not in ("stop","completed") or a.get("response_refusal"):c["unfinished"]+=1;continue
            t=a.get("response_text")
            t=src.matched.clean(EXTRA.sub("[masked]",t)) if isinstance(t,str) and not work.pi.BAD.search(t) else ""
            tok=ex.token(t) if t else ""
            if not tok or tok in seen:c["mask"]+=1;continue
            seen.add(tok);order.append(a["question_id"])
            known=name in ro.KNOWN
            role="known" if known else "held" if held(name,a["model_org"]) else "outside"
            ids.append([role,v,a["question_id"],a["model_reasoning_level"],name,tok]);ts.append(t);c[role]+=1
    qs=sorted({r[2] for r in ids if r[1]=="v2"},key=lambda k:ag.h("963/"+k))
    split={k:"train" if i<50 else "cal" if i<65 else "test" for i,k in enumerate(qs)}
    for r in ids:r[1]="v1" if r[1]=="v1" else split[r[2]]
    return ids,ts,c

def job(ts):
    from .intake944 import features,threadpool_limits,np
    with threadpool_limits(1):return features(ts).astype(np.float16)

def main():
    from multiprocessing import Pool
    from .intake944 import np
    ids,ts,c=build()
    with gzip.open(RAW/"text963.jsonl.gz","wt",encoding="utf-8") as f:
        for r,t in zip(ids,ts):f.write(json.dumps([*r,t])+"\n")
    with Pool(6) as pool:x=np.vstack(pool.map(job,[ts[i:i+256] for i in range(0,len(ts),256)]))
    np.savez_compressed(RAW/"bank963.npz",ids=np.asarray(ids),x=x)
    out=dict(source=K,rev=REV,counts=c,splits=Counter(r[1]+"/"+r[0] for r in ids),
        known={m:sum(r[4]==m for r in ids) for m in ro.KNOWN},outside=Counter(r[4] for r in ids if r[0]!="known"))
    ag.record(ROOT/"reports/collect963.json",out);print(dict(c),dict(out["splits"]),out["known"])
if __name__=="__main__":main()
