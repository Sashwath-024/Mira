"""Rebuild the exposed HF benchmark features for local, offline comparisons."""
from .intake944 import v, ex, ROOT, ensure, features, np, file, save, digest, staging, threadpool_limits

ART=ex.RUN/"benchmark944.npz"
META=ROOT/"reports/benchmark944.json"

def main():
    test,prompts=v.dataset()
    ts=[r.text for r in test]
    ids=np.asarray([("benchmark",r.source,r.group,"configured",r.model,ex.token(r.text) if r.text else "") for r in test])
    base=ex.Unified().scores(ts)["mean"]
    x=features(ts)
    if not ART.exists():
        with staging(ART) as tmp:
            with tmp.open("wb") as f:np.savez_compressed(f,ids=ids,x=x,base=base)
    with np.load(ART,allow_pickle=False) as a:
        np.testing.assert_array_equal(a["ids"],ids)
        np.testing.assert_array_equal(a["x"],x)
        np.testing.assert_allclose(a["base"],base)
    result=dict(source=v.SOURCE,revision=v.REV,sha=digest(ART),prompts=prompts)
    if META.exists():ensure(file(META)==result,"replay")
    else:save(META,result)
    print(x.shape)

if __name__=="__main__":
    with threadpool_limits(1):v.work.guarded(main)
