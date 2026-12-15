"""Paired engineering accounting, without changing Pilot 4 acceptance."""
from collections import Counter
import re
from .collect import ROOT,REPAIR,DATA,file,MODELS,groups,replay,validate,save,ensure
from .study import repaired
from mira.pilot4.tasks import KIND


def measure():
    repaired()
    results={}
    for m in range(8):
        for e,p,cells in groups(m):
            name=MODELS[m]["label"]+"/"+e
            group=results.setdefault(name,dict(counts=Counter(),old_losses=Counter(),corrected_losses=Counter()))
            s=group["counts"]
            original=iter(file(DATA/f"{m}-{e}-{p}.json"))
            for cell,answers in zip(cells,file(REPAIR/f"{m}-{e}-{p}.json")["answers"],strict=True):
                for ok,a in zip(replay(cell,e,stored=answers),answers,strict=True):
                    attempts=next(original)
                    first,end=attempts[0],attempts[-1]
                    ensure(tuple(end["id"][:4])==cell,"source mismatch")
                    old=validate(end) and end["text"].startswith(first["text"])
                    s.update(n=1,old_ok=int(old),first_limit=int(first["stop"]=="limit"),new_ok=ok,
                             old_cap=int(end["stop"]=="limit"),prefix=int(validate(end) and not old),
                             role_cap=int(end["stop"]=="limit" and bool(re.search(r"\n(User|System|Assistant):",end["text"]))),
                             recovered=int(ok and not old),lost=int(old and not ok),new_cap=int(a["stop"]=="limit"),
                             old_tokens=sum(q["input"]+q["output"] for q in attempts),
                             new_tokens=a["input"]+a["output"],over384=int(ok and a["output"]>384))
                    if not old:
                        group["old_losses"][KIND[cell[2]]]+=1
                    if not ok:
                        group["corrected_losses"][KIND[cell[2]]]+=1
            ensure(next(original,None) is None,"extra entries")
    save(ROOT/"reports/pilot5-remediation.json",results)
    for key,vals in results.items():
        print(key,*[vals["counts"][k] for k in ("n","old_ok","old_cap","prefix","role_cap","new_ok","over384","lost")])
    print(sum((v["counts"] for v in results.values()),Counter()))


if __name__=="__main__":
    measure()
