"""Owner-approved test on Claude Code history stored on this PC. Test only. Text stays in memory, results stay under data/."""
import json,sys
from collections import Counter
from pathlib import Path
from . import collect965 as c

def replies(root=Path.home()/".claude/projects"):
    out=[];n=Counter();seen=set()
    for p in sorted(root.rglob("*.jsonl")):
        n["files"]+=1;rows=[]
        with p.open(encoding="utf-8",errors="ignore") as f:
            for l in f:
                try:rows.append(json.loads(l))
                except (ValueError,RecursionError):n["badline"]+=1
        for kind,m,t in c.session(rows):
            label=c.name(m)
            if kind not in ("claude-code","step") or not label:n["label"]+=1;continue
            if not t or len(t)<40:n["short"]+=1;continue
            t=c.src.matched.clean(c.EXTRA.sub("[masked]",t)) if not c.work.pi.BAD.search(t) else ""
            if not t:n["mask"]+=1;continue
            tok=c.co.ex.token(t)
            if tok in seen:n["duplicate"]+=1;continue
            seen.add(tok);out.append(["known" if label in c.ro.KNOWN else "outside","own",p.parent.name,c.ag.h(p.stem),label,tok,kind,t])
    return out,n
if __name__=="__main__":
    r,n=replies();print(dict(n));print(Counter((a[4],a[6]) for a in r));print("projects",len({a[2] for a in r}),"sessions",len({a[3] for a in r}))
