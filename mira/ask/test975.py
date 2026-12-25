"""Study 975 test: reserved lists, old and new Ask mode side by side. Run once, after the lock.

    python -m mira.ask.test975 dubias modeltrace archives pool.npz
"""
import json,sys
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
from . import decide as old,decide975 as new,extra975 as x,screen973 as q

def old_answer(p,cuts):
    W,b=np.array(p["weights"]),np.array(p["bias"])
    def f(lists):
        if old.machine(lists):return "random",[]
        c=cuts[str(len(lists))];return old.answer(old.join(p["models"],(np.array([q.features(a) for a in lists])@W+b).mean(0)),c["gap"],c["margin"],c["rival"])
    return f

def new_answer(p,cuts):
    def f(lists):c=cuts[str(len(lists))];return new.answer(new.score(p,lists),c["name"],c["company"])
    return f

def run(sets,f):
    out={}
    for k in (1,2,3):
        total=defaultdict(Counter);models=defaultdict(Counter)
        for (m,*_),v in sorted(sets.items()):
            m=q.TWINS.get(m,m)
            for j in range(0,len(v)-k+1,k):
                a,n=f(v[j:j+k]);a+="" if a in ("unknown","random") else " right" if new.right(a,n,m) else " wrong"
                total[new.who(m)][a]+=1;models[m][a+(": "+", ".join(n) if "wrong" in a else "")]+=1
        out[k]=dict(answers={a:dict(sorted(c.items())) for a,c in total.items()},models={a:dict(c.most_common()) for a,c in sorted(models.items())})
    return out

if __name__=="__main__":
    dubias,trace,folder,pool=sys.argv[1:];s=x.seen(dubias);cuts=json.loads(new.CUTS.read_text());alone=Path(pool).with_name("no_modeltrace.json")
    new.save(pool,["ref","old","held","res","syn"],alone);g=np.random.default_rng(20261223)
    sets={"ModelTrace, reserved half":x.modeltrace(trace,s,"test"),"raw archives":x.archives(folder,s),
        "computer-made":{("random",str(i)):[g.integers(1,356,300).tolist() if i%2 else (g.permutation(355)[:300]+1).tolist() for _ in range(3)] for i in range(300)}}
    ways={"974":old_answer(json.loads(old.MODEL.read_text()),json.loads(old.CUTS.read_text())),"975":new_answer(json.loads(new.MODEL.read_text()),cuts),"975 without ModelTrace in training":new_answer(json.loads(alone.read_text()),cuts)}
    out={a:{b:run(v,f) for b,f in ways.items()} for a,v in sets.items()};(Path(__file__).parents[2]/"reports/test975.json").write_text(json.dumps(out,indent=1)+"\n")
    for a,r in out.items():
        for k in (1,2,3):
            for b,v in r.items():print(a,"|",k,"|",b,"|",v[k]["answers"])
