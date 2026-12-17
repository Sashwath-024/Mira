"""Descriptive after assessment. No fitting, new policies or threshold changes."""
import numpy as np
from mira.pilot6.tasks import TEST as OLD
from mira.pilot6.data import Rows as Previous
from .data import Rows
from .tasks import TEST,KINDS
from .collect import save,file,ROOT,digest,ensure
from .frozen import Frozen
from .evaluate import REPORT


def summary(f,r):
    b=f.encode(r)
    text=r.text.reshape(r.shape)[:,:10]
    valid=b["ok"][:,:10]
    zero=(f.vec.transform(r.text).getnnz(axis=1)==0).reshape(r.shape)[:,:10]
    z=b["z"][:,:10]
    same=[]
    for t,ok in zip(text.transpose(0,2,1).reshape(-1,10),valid.transpose(0,2,1).reshape(-1,10)):
        values=t[ok]
        same.append(len(set(values.tolist())))
    mask=b["kind"][:,8]
    gap=z[:,8,:,8]-z[:,8,:,6]
    return dict(valid=int(valid.sum()),zero_vector=int((zero&valid).sum()),distinct_per_task=float(np.mean(same)),
                median_chars=float(np.median(list(map(len,text[valid])))),correct8=int((z[:,:,:8].sum(2).argmax(2)==np.arange(10)).sum()),
                known_episodes=len(text)*10,coder7_vs_coder1500_by_slot=[float(gap[mask==i].mean()) for i in range(10)],
                coder7_empty_vectors=int((zero[:,8]&valid[:,8]).sum()),coder7_total=int(valid[:,8].sum()))


def main():
    f=Frozen()
    r=Rows(TEST)
    out=dict(previous=summary(f,Previous(OLD,range(10),"blind")),current=summary(f,r),current_kinds=list(KINDS))
    result=file(REPORT)
    path=ROOT/"runs"/next(iter(result["runs"]))/"decisions.npz"
    ensure(digest(path)==result["sha256"],"decisions")
    complete=r.good.reshape(r.shape)[:,10:,:6].all(-1)
    out["complete_six"]=complete.sum(0).tolist()
    with np.load(path,allow_pickle=False) as a:
        for name in ("confidence","pooled"):
            out[name]=(a["fixed-6-accept-"+name][:,10:]&complete).sum(0).tolist()
    save(ROOT/"reports/pilot7-transfer.json",out)
    print(out)


if __name__=="__main__":
    main()
