"""Verify message boundaries for retained candidates. No text persisted."""
from . import intake944 as src
from .intake944 import (ROOT, ex, digest, ensure, file, save, np, staging, work,
                         matched, ThreadPoolExecutor, Counter, subprocess)
ART=ex.RUN/"validated944.npz"
META=ROOT/"reports/validated944.json"

def strict(records):
    if any(isinstance(r.get("event"),dict) for r in records):
        audit,rows=src.parse(records)
        return audit,[r for r in rows if matched.clean(r[2])==r[2]]
    eligible=[r for r in records if r.get("type")=="assistant" or
              (r.get("type")=="message" and isinstance(r.get("message"),dict) and r["message"].get("provider"))]
    return src.parse(eligible)

def fetch(item):
    try:return work.download(item,strict)
    except (OSError,subprocess.SubprocessError):return Counter(unavailable=1),[]

def mask():
    ensure(digest(ART)==file(META)["sha"] and digest(src.BANK)==file(META)["bank"],"verification")
    with np.load(ART,allow_pickle=False) as a:return a["keep"]

def main():
    ensure(digest(src.BANK)==file(src.META)["sha"],"bank")
    with np.load(src.BANK,allow_pickle=False) as a:ids=a["ids"]
    need=np.array([tier=="linked" or (tier=="message" and label.startswith("claude-"))
                   for _,_,_,tier,label,_ in ids])
    keep=~need
    keys=set(ids[need,2])
    items=[r for r in src.inventory() if r[4] in keys]
    size=sum(item[3] for item in items)
    ensure(len(items)==len(keys) and size<=1200000000,"budget")
    print(len(items),size,flush=True)
    unavailable=0
    with ThreadPoolExecutor(4) as pool:
        for i,(audit,rows) in enumerate(pool.map(fetch,items)):
            valid={(t,m,ex.token(text)) for t,m,text in rows}
            unavailable+=audit["unavailable"]
            for j in np.flatnonzero(need&(ids[:,2]==items[i][4])):
                keep[j]=tuple(ids[j,3:]) in valid
            if i%50==0:print(i,int(keep.sum()),flush=True)
    if not ART.exists():
        with staging(ART) as tmp:
            with tmp.open("wb") as f:np.savez(f,keep=keep)
    with np.load(ART,allow_pickle=False) as a:np.testing.assert_array_equal(a["keep"],keep)
    out=dict(files=len(items),bytes=size,unavailable=unavailable,reviewed=int(need.sum()),
             excluded=Counter(ids[~keep,4].tolist()),remaining=int(keep.sum()),sha=digest(ART),bank=digest(src.BANK))
    print(out)
    if META.exists():ensure(file(META)==out,"replay")
    else:save(META,out)

if __name__=="__main__":work.guarded(main)
