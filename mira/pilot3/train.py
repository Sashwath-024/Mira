"""Create private out-of-panel classifier scores. No sealed/test data path."""
import json
import platform
import subprocess
import time
from importlib.metadata import version
import numpy as np
from mira.storage import direct,atomic_text
from .collect import ROOT,utc,digest
from .evidence import read
from .encoder import embed
from .fit import features,fit


def main():
    folder=direct(ROOT/"runs"/f"pilot3-{time.time_ns()}")
    folder.mkdir(parents=True)
    print(folder,flush=True)
    state=dict(started=utc(),status="started",python=platform.python_version(),
               revision=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
               packages={k:version(k) for k in ("torch","scikit-learn","numpy","scipy","transformers","safetensors")})
    def save():
        atomic_text(folder/"training.json",json.dumps(state,indent=2))
    save()
    try:
        rows,audit,files=read()
        state["audit"]=audit
        atomic_text(folder/"files.json",json.dumps(files,sort_keys=True))
        em=embed(rows,folder/"minilm.npy")
        if em.shape!=(800,384):
            raise ValueError("encoder shape")
        logits=fit(features(rows),em,folder)
        np.savez_compressed(folder/"logits.npz",**logits)
        state.update(status="complete",hashes={p.name:digest(p) for p in sorted(folder.iterdir())
                                               if p.name!="training.json"})
    except Exception as exc:
        state.update(status="failed",failure=type(exc).__name__)
        raise
    finally:
        state["end"]=utc()
        save()


if __name__=="__main__":
    main()
