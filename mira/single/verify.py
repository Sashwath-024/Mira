"""Read-only local verification of the frozen experiment and desktop policy."""
import numpy as np
from .data import BASE, ROOT, ensure, digest, file, dataset, NEW
from .evaluate import REPORT, measure, paired, thresholds
from .transfer import load
from . import active, compact
from .tables import render


def diagnostic(module, name):
    a=file(ROOT/f"reports/single-{name}.json")
    ensure(file(module.DEST/"lock.json")==module.design(), "design drift")
    ensure(file(module.DEST/"bank.json")==module.bank(), "reference drift")
    ensure(len(a["files"])==38 and len(a["stats"])==38, "slots")
    ensure({(v["draw"],v["source"]) for v in a["stats"]}==
           {(r,m) for r in range(3) for m in range(14 if r==2 else 12)},"grid")
    valid=np.zeros((3,14),bool)
    for row in a["stats"]:
        r,m=row["draw"],row["source"]
        p=module.path(r,m)
        ensure(digest(p)==a["files"][p.name],"generation drift")
        valid[r,m]=row["valid"]
    for method in a["methods"].values():
        ensure(method["correct"]==sum(i==p for i,p in enumerate(method["pred"][:12])),"hits")
    print(name,int(valid.sum()),"valid slots,",int(valid[:,:12].all(0).sum()),"complete sources")


def main():
    a=file(REPORT)
    run=ROOT/"runs"/a["run"]
    ensure(a==file(run/"result.json"),"report drift")
    ensure((ROOT/"reports/single-tables.csv").read_text(encoding="utf8")==render(a["results"]),"tables")
    ensure(a["data"]==digest(ROOT/"reports/single-data.json"),"source receipt")
    ensure(digest(BASE/"external.json")==file(ROOT/"reports/single-external-source.json")["sha256"],"external")
    meta=file(BASE/"bge.json")
    ensure(meta["data"]==a["data"] and digest(BASE/"bge.npy")==meta["digest"],"embeddings")
    load()
    ensure(a["files"]["decisions.npz"]==digest(run/"decisions.npz"),"decisions")
    x,y,s,k,d=dataset()
    x,y,s,k,d=[v[s!="fit"] for v in (x,y,s,k,d)]
    with np.load(run/"decisions.npz",allow_pickle=False) as f:
        for key,value in zip(("y","split","item","domain","characters"),(y,s,k,d,list(map(len,x))),strict=True):
            np.testing.assert_array_equal(f[key],value)
        p={m:f[m] for m in a["cuts"]}
    ensure(thresholds({m:v[s=="cal"] for m,v in p.items()})==a["cuts"],"calibration")
    for group in ("test","novel","dev","cal",*NEW):
        take=d==group if group in NEW else s==group
        for m,v in p.items():
            ensure(measure(v[take],y[take],x[take]!="",a["cuts"][m])==a["results"][group][m],"metrics")
        if group in ("test","novel"):
            v=p["ensemble"][take]
            show=(v.max(1)>=a["cuts"]["ensemble"]) & np.array([len(t.strip())>20 for t in x[take]])
            good=y[take]<4
            hit=v.argmax(1)==y[take]
            print(group,"displayed known / known, right displayed, displayed outside / outside",
                  int((show&good).sum()),int(good.sum()),int((hit&show).sum()),int((show&~good).sum()),int((~good).sum()))
    stats=paired(p["ensemble"],p["char"],x,y,s,k,d)
    ensure(all(a["primary"][k]==v for k,v in stats.items()),"interval")
    diagnostic(active,"probe")
    diagnostic(compact,"compact")
    print("Verified saved metrics, assets and active collections.")


if __name__=="__main__":
    main()
