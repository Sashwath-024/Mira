"""Study 995 once more on the 991 rows, so straight quotes are the only planned change. --encoder, --version, or score with --final and --app. See research/study996.md."""
import sys
from . import encoder963 as en,encoder991 as e1,encoder993 as e3,fit995 as f,form995 as f5,score995 as s
from .train962 import ROOT
OUT=ROOT/"data/study996"
f.CKPT=en.ENC/"tuned996.pt";f.STATE=OUT/"state996.pt";f.ART=f.t.ex.RUN/"model996.npz";f.COMPANY=OUT/"company996.npz";f.BANK="training991";f.rows=e1.training;f.form=lambda:"quotes"
s.TAG="996";s.REPORT=ROOT/"reports/tiers996.json";s.CACHE=OUT/"cache"

def data():
    R,w,c=e1.training();return [(f5.quotes(r[0]),*r[1:]) for r in R],w,c
if __name__=="__main__":
    OUT.mkdir(parents=True,exist_ok=True)
    if "--encoder" in sys.argv:e3.train(epochs=1,data=data,start_from=e1.CKPT,ckpt=f.CKPT,state=f.STATE,copies=False)
    elif "--version" in sys.argv:f.version()
    else:s.main()
