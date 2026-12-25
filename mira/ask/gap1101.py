"""Study 1101: the taught rules of 1100 with a wider short list inside Kimi.

    python -m mira.ask.gap1101 old-pool.npz new-pool.npz out.json
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
import json,sys
from pathlib import Path
from . import decide975 as d,decide978 as v,taught1100 as t

PLAIN=v.narrow;WIDE=0
def narrow(m,scores,gap,wide={}):return PLAIN(m,scores,max(gap,WIDE) if {a.split("-")[0] for a in m["close"]}=={"kimi"} else gap)
INIT=d.init
def init(path):
    INIT(path);v.narrow=narrow

def shares(p,k):
    p=p[k];right=lambda g:p[g].get("exact right",0)+p[g].get("short list right",0);wrong=lambda g,*a:sum(p[g].get(x+" wrong",0) for x in a)
    return dict(right=round(right("listed"),2),wrong=round(wrong("listed","exact","short list"),2),outside=round(wrong("outside","exact","short list","company"),2))

if __name__=="__main__":
    d.init=init;old=t.practice(sys.argv[1]);out={"live":{k:shares(old,k) for k in(1,2,3)}}
    for WIDE in(6,8,10,12):
        new=t.practice(sys.argv[2]);r={k:shares(new,k) for k in(1,2,3)};L=out["live"]
        r["passes"]=all(r[k]["right"]>=L[k]["right"]-.5 and r[k]["wrong"]<=L[k]["wrong"]+.5 and r[k]["outside"]<=L[k]["outside"]+.5 for k in(1,3))
        r["kimi"]={k:{g:new[k][g] for g in new[k] if g.startswith("kimi")} for k in(1,3)};out[f"gap {WIDE}"]=r;print(WIDE,{k:r[k] for k in(1,2,3,"passes")},flush=True)
    print(out["live"]);Path(sys.argv[3]).write_text(json.dumps(out,indent=1)+"\n")
