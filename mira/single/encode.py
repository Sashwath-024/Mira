"""Use cached verified offline BGE and no hosted services."""
import numpy as np
from mira.pilot6.models import embeddings
from .data import dataset,BASE,digest,save,direct,ensure
from mira.storage import staging


def main():
    x=dataset()[0]
    target=direct(BASE/"bge.npy")
    a=embeddings(x)
    if target.exists():
        np.testing.assert_allclose(a,np.load(target,allow_pickle=False))
    else:
        with staging(target) as tmp:
            with tmp.open("wb") as f:
                np.save(f,a,allow_pickle=False)
    save(BASE/"bge.json",dict(digest=digest(target),data=digest(BASE.parent.parent/"reports/single-data.json")))
    print(a.shape)


if __name__=="__main__":
    main()
