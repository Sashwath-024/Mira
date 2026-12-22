"""Bounded, content-free archive of derived features from public development work."""
import re, subprocess
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from sklearn.feature_extraction.text import HashingVectorizer
from . import verify942 as v, matched, linked, refit
from .verify942 import ex,work,TARGETS,ROOT,digest,ensure,h,file,save,staging,threadpool_limits

BANK=ex.RUN/"sessions944.npz"
META=ROOT/"reports/intake944.json"
INDEX=ROOT/"reports/sources944.json"
PINS=[(refit.F,refit.V,"cc-by-4.0"),(refit.p.SOURCE,refit.p.REV,"mit"),
      ("thomasmustier/clean-slides-sessions","5e53f2d2805c7a64fb2a723dd81601e504629c87","mit"),
      ("julien-c/pi-sessions","700416886204bcdbca133373daed3d2504c853cf","cc-by-4.0")]
WIDTH=2048
def features(ts):
    views=[]
    for kind in ("word","char","shape"):
        vec=HashingVectorizer(analyzer="word" if kind=="word" else "char",
            preprocessor=v.shape if kind=="shape" else None,
            ngram_range=(1,2) if kind=="word" else (2,5),lowercase=False,
            token_pattern=r"(?u)\w+|[^\w\s]" if kind=="word" else None,
            n_features=WIDTH,dtype=np.float32)
        views.append(vec.transform(ts).toarray())
    return np.column_stack(views+[np.stack([v.style(t) for t in ts]).astype(np.float32)])

def split(k):
    owner=k.split("/")[0]
    if owner in ("Neurips-2026-MLIntern-Repro","AlinCiocan"):return "held"
    if owner in ("thomasmustier","julien-c","WaynnEugene","pngwn"):return "outside"
    return "cal" if int(h(owner)[:2],16)%5==0 else "train"

def inventory():
    ensure(digest(work.SURVEY)==work.PIN,"survey")
    items=[]
    for k,rev,lic,names,fs in file(work.SURVEY):
        if re.search("repro|neurips|advjudge-2512|drifting-2602|regt-2608|iaf-table5",k,re.I) or k.startswith(("pngwn/","WaynnEugene/")):
            items.extend((k,rev,lic,n,key,p) for p,n,key in fs)
    for k,rev,lic in PINS:
        for a in work.hf("/"+k+"/tree/"+rev+"?recursive=true"):
            p=a["path"]
            if p.endswith(".jsonl") and not p.endswith("manifest.jsonl") and 0<a["size"]<=16000000:
                items.append((k,rev,lic,a["size"],a.get("lfs",a)["oid"],p))
    held=set().union(*(refit.paper(r[0]) for r in items if split(r[0]) in ("held","cal","outside")))
    protected=set().union(*(refit.paper(r[0]) for r in items if split(r[0]) in ("held","outside")))
    seen=set()
    rows=[]
    for item in sorted(items,key=lambda x:(["outside","held","cal","train"].index(split(x[0])),x)):
        k,rev,lic,n,key,p=item
        ensure(lic in ("mit","cc-by-4.0","apache-2.0"),"license")
        if split(k)=="cal" and refit.paper(k)&protected:continue
        if key in seen or (split(k)=="train" and refit.paper(k)&held):continue
        seen.add(key)
        rows.append(item)
    ensure(len(rows)<=1400 and sum(r[3] for r in rows)<=1700000000,"budget")
    return rows

def parse(records):
    if any(r.get("type")=="turn_context" for r in records):
        row=matched.codex(records,True)
        return Counter(codex_file=1),[("context",*row)] if row and row[1] else []
    if any(isinstance(r.get("event"),dict) for r in records):
        counts,rows=linked.parse(records)
        return counts,[a for a in rows if a[0]=="linked"]
    counts=Counter()
    rows=[]
    for r in records:
        m=r.get("message")
        if not isinstance(m,dict) or m.get("role")!="assistant":continue
        if r.get("isSidechain") or r.get("isApiErrorMessage") or m.get("errorMessage") or any(
                m.get(a) for a in ("toolCalls","tool_calls","toolCall","function_call")):
            counts["nonfinal"]+=1
            continue
        stops={m[k] for k in ("stopReason","stop_reason","finish_reason") if m.get(k)}
        if len(stops)!=1 or not stops<={"stop","end_turn","STOP"}:
            counts["nonfinal"]+=1
            continue
        raw=m.get("model")
        label=work.release(raw)
        provider=m.get("provider")
        if label and provider and provider not in (("openai","openai-codex"),("anthropic",),("google",))[refit.visible.family(label)]:
            counts["provider"]+=1
            continue
        if not label and isinstance(raw,str):
            if provider=="hf-pinned" and raw.lower().startswith(("deepseek-ai/deepseek-v4","moonshotai/kimi-k3")):
                label="outside-"+raw.split("/")[0].lower()
            elif provider=="llama-cpp" and raw.startswith("ggml-org/gemma-4"):label="outside-gemma4"
        if not label or any(a and a!=raw and work.release(a)!=label for a in (r.get("requestedModel"),m.get("requestedModel"))):
            counts["label"]+=1
            continue
        s=work.visible(m.get("content"))
        t=matched.clean(s) if s and not work.pi.BAD.search(s) else ""
        if t:rows.append(("message",label,t))
        else:counts["filtered"]+=1
    return counts,rows

def fetch(item):
    try:return work.download(item,parse)
    except (OSError,subprocess.SubprocessError):return Counter(unavailable=1),[]

def main():
    items=inventory()
    print(len(items),sum(i[3] for i in items),flush=True)
    prior={i[4] for i in file(work.INDEX)}
    audit=Counter()
    index=[]
    rows=[]
    seen=set()
    with ThreadPoolExecutor(4) as pool:
        for i,(counts,answers) in enumerate(pool.map(fetch,items)):
            k,rev,lic,n,key,_=items[i]
            audit.update(counts)
            before=len(rows)
            for tier,label,text in answers:
                token=ex.token(text)
                if token in seen:
                    audit["duplicate"]+=1
                    continue
                seen.add(token)
                rows.append((split(k),k,key,tier,label,token,text))
            index.append([k,rev,lic,n,key,split(k),len(rows)-before,bool(counts["unavailable"])])
            if i%100==0:print(i,len(rows),flush=True)
    meta=dict(audit=audit,files=len(items),bytes=sum(i[3] for i in items),
        distinct_repositories=len({r[1] for r in rows}),outside935=sum(r[2] not in prior for r in rows),
        from_new_survey_files=sum(r[2] not in prior and r[1] not in {p[0] for p in PINS} for r in rows),
        tiers=Counter(r[3] for r in rows),counts={g:Counter(r[4] for r in rows if r[0]==g)
           for g in ("held","outside","train","cal")})
    print(meta,flush=True)
    x=features([r[-1] for r in rows])
    ids=np.asarray([r[:-1] for r in rows])
    if not BANK.exists():
        with staging(BANK) as tmp:
            with tmp.open("wb") as f:np.savez_compressed(f,x=x,ids=ids)
    with np.load(BANK,allow_pickle=False) as a:
        np.testing.assert_array_equal(a["ids"],ids)
        np.testing.assert_array_equal(a["x"],x)
    meta["sha"]=digest(BANK)
    for path,obj in ((INDEX,index),(META,meta)):
        if path.exists():ensure(file(path)==obj,"replay")
        else:save(path,obj)

if __name__=="__main__":
    with threadpool_limits(1):work.guarded(main)
