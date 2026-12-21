"""Metadata only. No user content retained."""
from .expand import ROOT,direct,save,get,json,ThreadPoolExecutor,re
from collections import Counter
BASE=ROOT/"data/work935"
HF="https://huggingface.co/"
def hf(q):
    return json.loads(get(HF+"api/datasets"+q,20000000))
def listed():
    seen={}
    for q in ["search=repro-trace&limit=1000","author=Neurips-2026-MLIntern-Repro&limit=1000","search=neurips26&limit=1000","search=agent-traces&limit=500"]:
        for r in hf("?"+q+"&full=true"):
            k=r["id"]
            if r["gated"] or "trace" not in k.lower() or r["lastModified"][:7]<'2026-09':continue
            lic=next((t[8:] for t in r["tags"] if t.startswith("license:")),"")
            if lic in ("mit","cc-by-4.0","cc0-1.0","apache-2.0") and re.fullmatch(r"[\w.-]+/[\w.-]+",k) and re.fullmatch("[a-f0-9]{40}",r["sha"]):
                seen[k]=(k,r["sha"],lic)
    return sorted(seen.values())

def card(row):
    k,v,lic=row
    try:
        s=get(HF+"datasets/"+k+"/raw/"+v+"/README.md",150000).decode().lower()
        if not re.search("redact|scrub|saniti[sz]|anonymi[sz]|pii removal",s):return
        if re.search("unredacted (?:secret|credential|private)|do not train|no training|not for training",s):return
        names=sorted(set(re.findall(r"(?:claude-(?:opus|haiku|fable|sonnet)-5|gemini-4|gpt-6)[a-z0-9.-]*",s)))
        tree=hf("/"+k+"/tree/"+v+"?recursive=true")
        data=[]
        for r in tree:
            p=r["path"]
            if p.endswith(".jsonl") and ".." not in p and re.fullmatch(r"[\w./ +:-]+",p) and 1000<r["size"]<=16000000:
                data.append([p,r["size"],r.get("lfs",r)["oid"]])
        if data:return [k,v,lic,names,data]
    except (ValueError,KeyError,OSError,__import__("subprocess").SubprocessError):return
if __name__=="__main__":
    direct(BASE).mkdir(exist_ok=True)
    items=listed()
    print(len(items))
    with ThreadPoolExecutor(4) as pool:
        rows=[]
        for i,r in enumerate(pool.map(card,items)):
            if r:rows.append(r)
            if i%40==0:print(i,len(rows))
    save(BASE/"survey.json",rows)
    print(len(rows),Counter(m for r in rows for m in r[3]))
