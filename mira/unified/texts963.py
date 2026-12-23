"""Re-read the pinned independent test sources and keep masked text locally for the encoder.
Every other write is disabled, and a text is kept only if its token is in the recorded bank."""
import gzip,importlib,json,sys
from .collect962 import ex,ROOT,ag
from . import transfer949 as r
OUT=ROOT/"data/bench963"
NAMES=("sol958","project953","strict956","receipt957","team949")

def capture(name):
    m=importlib.import_module("mira.unified."+name)
    bank=r.load(m.ART,m.REPORT);want=set(bank["ids"][:,5])-{""};got={}
    real=ex.token
    def token(t):
        k=real(t)
        if k in want:got[k]=t
        return k
    ex.token=token
    ag.persist=ag.record=lambda *a,**k:(_ for _ in ()).throw(SystemExit(0))
    try:m.main()
    except SystemExit:pass
    finally:ex.token=real
    with gzip.open(OUT/("text-"+name+".json.gz"),"wt",encoding="utf-8") as f:json.dump(got,f)
    print(name,len(got),"of",len(want),flush=True)
if __name__=="__main__":capture(sys.argv[1])
