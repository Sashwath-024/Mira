"""Only the pending Phi source uses two parallel slots and 2048 context each."""
from mira.pilot4.engine import OPTIONS
from .collect import main,OUT,PS,ensure,save,ROOT,HERE,lock

if __name__=="__main__":
    ensure(all((OUT/f"{m}-{p}.json").exists() for p in PS for m in range(11)),"other sources pending")
    OPTIONS[OPTIONS.index("-np")+1]="2"
    OPTIONS[OPTIONS.index("-c")+1]="4096"
    save(ROOT/"data/pilot9-phi.json",dict(options=OPTIONS,lock=lock([HERE/"phi.py",ROOT/"research/pilot9-phi.md"])))
    main()
