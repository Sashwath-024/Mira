"""Features for the study 969 agent replies. Columns: role, split, group, source, label, token, kind."""
import gzip,json,sys
from multiprocessing import Pool
import numpy as np
from .collect969 import OUT,path
from .collect963 import job

def read(which):
    """One set in the shared (ids, features, texts) form, per source."""
    with np.load(OUT/f"bank{which}.npz",allow_pickle=False) as a:ids,x=a["ids"],a["x"].astype(np.float32)
    ts=[json.loads(l)[7] for l in gzip.open(path(which),"rt",encoding="utf-8")]
    return {str(s):(ids[ids[:,3]==s],x[ids[:,3]==s],[t for t,k in zip(ts,ids[:,3]==s) if k]) for s in sorted(set(ids[:,3]))}

def main():
    which="final" if "--final" in sys.argv else "cal";rows=[json.loads(l) for l in gzip.open(path(which),"rt",encoding="utf-8")]
    ids=[[r[0],r[1],r[3],r[2],*r[4:7]] for r in rows];ts=[r[7] for r in rows]
    with Pool(6) as pool:x=np.vstack(pool.map(job,[ts[i:i+256] for i in range(0,len(ts),256)]))
    np.savez_compressed(OUT/f"bank{which}.npz",ids=np.asarray(ids),x=x);print(len(ids),"rows")
if __name__=="__main__":main()
