"""Features for the study 970 agent replies, in the 969 layout."""
import gzip,json,sys
from multiprocessing import Pool
import numpy as np
from .collect970 import OUT,path
from .collect963 import job

def rows(which):return [json.loads(l) for l in gzip.open(path(which),"rt",encoding="utf-8")]

def raw(which):
    with np.load(OUT/f"bank{which}.npz",allow_pickle=False) as a:return a["ids"],a["x"]

def read(which,merge=None):
    """Sets per source, or one set under a single name."""
    ids,x=raw(which);ts=[r[7] for r in rows(which)]
    if merge:return {merge:(ids,x.astype(np.float32),ts)}
    return {str(s):(ids[ids[:,3]==s],x[ids[:,3]==s].astype(np.float32),[t for t,k in zip(ts,ids[:,3]==s) if k]) for s in sorted(set(ids[:,3]))}

def main():
    for which in (["final"] if "--final" in sys.argv else ["train","cal"]):
        rs=rows(which);ids=[[r[0],r[1],r[3],r[2],*r[4:7]] for r in rs];ts=[r[7] for r in rs]
        with Pool(6) as pool:x=np.vstack(pool.map(job,[ts[i:i+256] for i in range(0,len(ts),256)]))
        np.savez_compressed(OUT/f"bank{which}.npz",ids=np.asarray(ids),x=x);print(which,len(ids),"rows")
if __name__=="__main__":main()
