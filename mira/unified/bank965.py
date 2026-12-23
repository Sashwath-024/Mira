"""Features for the study 965 coding replies. Training replies also give one random passage."""
import gzip,json
from multiprocessing import Pool
import numpy as np
from .collect965 import OUT,TEXT
from .collect963 import job
from .bank962 import passage
BANK=OUT/"bank965.npz"

def texts():
    with gzip.open(TEXT,"rt",encoding="utf-8") as f:return [json.loads(l) for l in f]

def read():
    with np.load(BANK,allow_pickle=False) as a:return a["ids"],a["x"]

def main():
    ids=[];ts=[]
    for *r,kind,t in texts():
        ids.append([*r,kind]);ts.append(t)
        crop=passage(t,r[5]) if r[1]=="train" else ""
        if crop:ids.append([*r,"part"]);ts.append(crop)
    with Pool(6) as pool:x=np.vstack(pool.map(job,[ts[i:i+256] for i in range(0,len(ts),256)]))
    np.savez_compressed(BANK,ids=np.asarray(ids),x=x);print(len(ids),"rows")
if __name__=="__main__":main()
