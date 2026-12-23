"""Features for the study 966 agent replies. Columns: role, split, group, source, label, token, kind."""
import gzip,json
from multiprocessing import Pool
import numpy as np
from .collect966 import OUT,TEXT
from .collect963 import job
from .bank962 import passage
BANK=OUT/"bank966.npz"

def texts():
    with gzip.open(TEXT,"rt",encoding="utf-8") as f:
        for l in f:
            role,split,source,group,label,tok,kind,t=json.loads(l);yield [role,split,group,source,label,tok,kind,t]

def read():
    with np.load(BANK,allow_pickle=False) as a:return a["ids"],a["x"]

def main():
    ids=[];ts=[]
    for *r,t in texts():
        ids.append(r);ts.append(t);crop=passage(t,r[5]) if r[1]=="train" and r[0]!="held" else ""
        if crop:ids.append([*r[:6],"part"]);ts.append(crop)
    with Pool(6) as pool:x=np.vstack(pool.map(job,[ts[i:i+256] for i in range(0,len(ts),256)]))
    np.savez_compressed(BANK,ids=np.asarray(ids),x=x);print(len(ids),"rows")
if __name__=="__main__":main()
