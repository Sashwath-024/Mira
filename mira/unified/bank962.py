"""Parallel masked fingerprints for study 962, whole replies plus one random passage per training reply."""
import gzip,json,re,sys,hashlib
from multiprocessing import Pool
import numpy as np
from .collect962 import OUT
from .intake944 import features,threadpool_limits

def passage(t,key):
    """A deterministic run of paragraphs, 200 to 1500 characters, so short replies are represented."""
    n=int(hashlib.sha256(key.encode()).hexdigest()[:12],16)
    want=200+n%1300
    if len(t)<want*1.3:return ""
    ps=[m.start() for m in re.finditer(r"(?:^|\n)(?=\S)",t) if m.start()<=len(t)-want]
    i=ps[(n>>16)%len(ps)] if ps else 0
    return t[i:i+want].strip()

def load(path):
    with gzip.open(path,"rt",encoding="utf-8") as f:
        next(f)
        return [json.loads(l) for l in f]

def one(path):
    role,label=path.name.removesuffix(".jsonl.gz").rsplit("_",1) if path.name.startswith("known_") else (path.name.split("_")[0],"")
    if path.name.startswith("neg_"):role="_".join(path.name.split("_")[:2])
    if not label:label=path.name.removesuffix(".jsonl.gz")[len(role)+1:]
    ids=[];ts=[]
    for s,g,tok,t in load(path):
        ids.append((role,s,g,"whole",label,tok));ts.append(t)
        crop=passage(t,tok)
        if crop:ids.append((role,s,g,"part",label,tok));ts.append(crop)
    if not ts:return [],np.empty((0,6198),np.float16)
    with threadpool_limits(1):
        x=np.vstack([features(ts[i:i+256]).astype(np.float16) for i in range(0,len(ts),256)])
    return ids,x

def main(which="bank"):
    kind=lambda n:"makers" if n.startswith("maker") else n.split("_")[0] if n.startswith("confirm") else "bank"
    paths=sorted(p for p in OUT.glob("*.jsonl.gz") if kind(p.name)==which)
    ids=[];spots=[];n=0
    raw=OUT/(which+"962.f16")
    with Pool(6) as pool,raw.open("wb") as f:
        for a,b in pool.imap(one,paths):
            ids+=a;n+=len(b);f.write(b.tobytes())
    where={}
    for r in ids:where.setdefault(r[5],set()).add((r[1],r[4]))
    # A reply seen under two labels or splits cannot teach or test anything.
    keep=np.array([len(where[r[5]])==1 for r in ids])
    np.savez_compressed(OUT/(which+"962.npz"),ids=np.asarray(ids),keep=keep)
    print(len(paths),"files",n,"rows, dropped",int((~keep).sum()))

def read(which="bank"):
    """Memory-mapped features. Rows marked not keep must be ignored."""
    with np.load(OUT/(which+"962.npz"),allow_pickle=False) as a:ids,keep=a["ids"],a["keep"]
    return ids,keep,np.memmap(OUT/(which+"962.f16"),dtype=np.float16,mode="r").reshape(len(ids),-1)
if __name__=="__main__":main("makers" if "--makers" in sys.argv else "confirm3" if "--confirm3" in sys.argv else "confirm4" if "--confirm4" in sys.argv else "confirm2" if "--confirm2" in sys.argv else "confirm" if "--confirm" in sys.argv else "bank")
