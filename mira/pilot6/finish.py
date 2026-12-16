"""Reassemble verified ranges, retry interrupted requests without accepting partial data."""
import argparse
import sys
import subprocess
from concurrent.futures import ThreadPoolExecutor
from .assets import STORE,TINY,SHARDS,check,direct,staging,BLOCK
from .danube import DANUBE
from .bge import WEIGHT,BASE


def ensure_part(job):
    src,i=job
    target=direct(STORE/(src["sha256"][:10]+"-"+str(i)))
    end=min(src["size"],i+BLOCK)
    if target.exists() and target.stat().st_size==end-i:
        return target
    with staging(target) as tmp:
        with tmp.open("wb") as f:
            start=i
            for attempt in range(12):
                with staging(STORE/(tmp.name+"-tail")) as part:
                    r=subprocess.run(["curl.exe","-q","--fail","--silent","--show-error","--location","--proto","=https",
                        "--range",f"{start}-{end-1}","--max-time","1800","--retry","2","-o",str(part),
                        "https://huggingface.co/{repo}/resolve/{revision}/{file}?download=true".format(**src)])
                    size=part.stat().st_size
                    if size>end-start:
                        raise ValueError("range changed")
                    if size and r.returncode in (0,18,28,56):
                        f.write(part.read_bytes())
                        start+=size
                    if start==end:
                        break
            if start!=end:
                raise ValueError("incomplete range")
    return target


def finish(src):
    target=direct((BASE if src==WEIGHT else STORE)/src["file"])
    if target.exists():
        check(target,src["sha256"])
        return
    with ThreadPoolExecutor(3) as pool,staging(target) as tmp:
        with tmp.open("wb") as f:
            for part in pool.map(ensure_part,[(src,i) for i in range(0,src["size"],BLOCK)]):
                f.write(part.read_bytes())
        check(tmp,src["sha256"])
    print(src["file"],"verified",flush=True)


if __name__=="__main__":
    names={"encoder":WEIGHT,"danube":DANUBE,"first":SHARDS[0],"second":SHARDS[1],"tiny":TINY}
    parser=argparse.ArgumentParser()
    parser.add_argument("names",nargs="+",choices=names)
    for name in parser.parse_args().names:
        finish(names[name])
