"""Explain losses, prompt overlap and runtime exposure without using them as features."""
import json
from collections import Counter
from .collect import DATA,ROOT,atomic_text,validate,direct,digest
from .read import read,ensure
from .tasks import GRID
from .assets import LABELS
from mira.pilot3.tasks import GRID as OLD


def audit():
    rows,a,files=read()
    reasons={}
    times={}
    for filename,h in files.items():
        if not filename[0].isdigit():
            continue
        path=direct(DATA/filename)
        ensure(digest(path)==h,"batch changed")
        for batch in json.loads(path.read_text(encoding="utf8")):
            last=batch[-1]
            key=last["env"],*last["id"]
            label=LABELS[key[1]]+"/"+key[0]
            counter=reasons.setdefault(label,Counter())
            t=times.setdefault(label,[])
            t.extend(x["utc"] for x in batch)
            counter["attempts"]+=len(batch)
            if rows[key]["ok"]:
                counter["recovered" if len(batch)>1 else "first_pass"]+=1
            elif last["overflow"]:
                counter["overflow"]+=1
            elif last["stop"]!="eos":
                counter["stop_"+last["stop"]]+=1
            elif not last["text"].strip():
                counter["empty"]+=1
            else:
                ensure(validate(last) and not last["text"].startswith(batch[0]["text"]),"unexplained loss")
                counter["prefix_mismatch"]+=1
    windows={k:[min(t),max(t)] for k,t in times.items()}
    ensure(sum(q["attempts"] for q in reasons.values())==a["attempts"],"attempt mismatch")
    previous={x["prompts"][0].strip().casefold() for panel in OLD for x in panel}
    current={x["prompts"][0].strip().casefold() for panel in GRID for x in panel}
    result=dict(sha256=a["sha256"],counts=reasons,utc=windows,exact_a_overlap=len(previous&current))
    atomic_text(ROOT/"reports/pilot4-quality.json",json.dumps(result,indent=2))
    print(result["exact_a_overlap"],sum(reasons.values(),Counter()))


if __name__=="__main__":
    audit()
