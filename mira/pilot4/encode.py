"""Cache a frozen, non-fitted encoder by source. Recheck all file hashes before reuse."""
from pathlib import Path
from hashlib import sha256
import argparse
import json
import numpy as np
from mira.pilot3.encoder import embed
from .read import read
from .collect import ROOT,direct,atomic_text,digest


def cached(m,rows):
    directory=direct(ROOT/"runs"/"four-encoder")
    directory.mkdir(exist_ok=True,parents=True)
    texts={k:(v["text"],) for k,v in rows.items() if k[1]==m}
    identity=sha256(json.dumps([[k,texts[k]] for k in sorted(texts)]).encode()).hexdigest()
    outfile=direct(directory/f"{m}.npy")
    log=direct(directory/f"{m}.json")
    if log.exists():
        info=json.loads(log.read_text())
        if info!={"key":identity,"hash":digest(outfile)}:
            raise ValueError("encoder cache changed")
        data=np.load(outfile,allow_pickle=False)
    else:
        data=embed(texts,outfile)
        atomic_text(log,json.dumps(dict(key=identity,hash=digest(outfile))))
    if data.shape!=(len(texts),384):
        raise ValueError("encoder shape")
    return dict(zip(sorted(texts),data,strict=True))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("source",type=int,nargs="+")
    for m in parser.parse_args().source:
        print(m,len(cached(m,read([m])[0])),flush=True)
