"""Resume preempted Pilot 6 downloads under the same frozen hashes."""
from concurrent.futures import ThreadPoolExecutor
import re,json,subprocess
from .assets import SHARDS,TINY,BLOCK,STORE,check,direct,staging
from .danube import DANUBE
from .bge import WEIGHT,BASE,FILES


def transfer(src,i,partial):
    target=direct(STORE/(src["sha256"][:10]+"-"+str(i)))
    end=min(src["size"],i+BLOCK)
    if target.exists() and target.stat().st_size==end-i:
        return target
    prefix=partial.read_bytes() if partial else b""
    if len(prefix)>end-i:
        raise ValueError("range")
    with staging(target) as tmp:
        if len(prefix)<end-i:
            with staging(tmp) as frag:
                subprocess.run(["curl.exe","-q","--fail","--silent","--show-error","--location","--proto","=https",
                    "--range",f"{i+len(prefix)}-{end-1}","--max-time","2400","--retry","3","-o",str(frag),
                    "https://huggingface.co/{repo}/resolve/{revision}/{file}?download=true".format(**src)],check=True)
                if frag.stat().st_size!=end-i-len(prefix):
                    raise ValueError("size")
                tail=frag.read_bytes()
        else:
            tail=b""
        tmp.write_bytes(prefix+tail)
    return target


def main():
    prev={}
    mapping={18808:SHARDS[0],12456:DANUBE,22376:WEIGHT}
    for entry in json.loads((STORE/"resume-map.json").read_text(encoding="utf-8-sig")):
        src=mapping[entry["worker"]]
        start=int(entry["part"].split("-")[0])
        if not re.fullmatch("tmp[a-z0-9_]{8}",entry["name"]):
            raise ValueError("temp")
        prev[src["file"],start]=direct(STORE/entry["name"])
    with ThreadPoolExecutor(7) as pool:
        jobs=[]
        for src in [WEIGHT,DANUBE,*SHARDS,TINY]:
            target=direct((BASE if src==WEIGHT else STORE)/src["file"])
            if target.exists():
                check(target,src["sha256"])
                continue
            futures=[pool.submit(transfer,src,i,prev.get((src["file"],i))) for i in range(0,src["size"],BLOCK)]
            jobs.append((src,target,futures))
        for src,target,futures in jobs:
            with staging(target) as tmp:
                with tmp.open("wb") as f:
                    for n,job in enumerate(futures,1):
                        f.write(job.result().read_bytes())
                        if n%20==0:
                            print(src["file"],n,flush=True)
                check(tmp,src["sha256"])
            print(src["file"],"verified",flush=True)


if __name__=="__main__":
    main()
