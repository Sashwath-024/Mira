"""Ask mode, fifth version: 978, with SWE-2.1 lists counted as Kimi K3 with thinking on.

SWE-2.1's makers say it was trained by reinforcement learning on Kimi K3 (https://cognition.com/blog/swe-2-1), and its
lists were made at full thinking. All other Kimi K3 lists have thinking off.

    python -m mira.ask.decide979 pool977.npz pool979.npz    relabel, choose cut-offs (cross-validated), write the browser copy
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
import sys
from pathlib import Path
import numpy as np
from . import decide978 as v
from .decide import SWE

CUTS=Path(__file__).parent/"cuts979.json"
if __name__=="__main__":
    D=dict(np.load(sys.argv[1]));D["model"]=np.where(D["model"]=="swe-2.1",SWE,D["model"].astype("U40"));np.savez(sys.argv[2],**D)
    v.check(sys.argv[2],"reports/check979.json",CUTS);v.build(sys.argv[2],CUTS)
