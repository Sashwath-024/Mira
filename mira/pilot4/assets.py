"""Fetch only the three pinned public checkpoints using resumable verified parts."""
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from mira.pilot2.assets import BASE,check,digest
from mira.storage import direct,staging
from .tasks import ROOT

CAT=ROOT/"catalogue/pilot4.json"
MODELS=json.loads(CAT.read_text())
LABELS=[s["label"] for s in MODELS]
STORE=ROOT/"data/pilot4-models"
SIZES=[1117320736,1117320768,1545303328]
BLOCK=32*1024*1024


def location(m):
    first=direct((BASE if m<5 else STORE)/MODELS[m]["file"])
    if m>=5 and (not first.exists() or first.stat().st_size!=SIZES[m-5]):
        return direct(STORE/"verified"/MODELS[m]["file"])
    return first


def part(request):
    m,start,end=request
    source=MODELS[m]
    url=f"https://huggingface.co/{source['repo']}/resolve/{source['revision']}/{source['file']}?download=true"
    path=direct(STORE/"parts"/f"{m}-{start}")
    if not path.exists() or path.stat().st_size!=end-start+1:
        with staging(path) as tmp:
            subprocess.run(["curl.exe","-q","--silent","--show-error","--fail","--location","--proto","=https",
                            "--range",f"{start}-{end}","--max-time","240","--retry","2","-o",str(tmp),url],check=True)
            if tmp.stat().st_size!=end-start+1:
                raise ValueError("range mismatch")
    return path


if __name__=="__main__":
    for sub in ["parts","verified"]:
        direct(STORE/sub).mkdir(parents=True,exist_ok=True)
    for m in (6,7,5):
        target=location(m)
        if not target.exists():
            size=SIZES[m-5]
            requests=[(m,s,min(size,s+BLOCK)-1) for s in range(0,size,BLOCK)]
            with ThreadPoolExecutor(6) as pool, staging(target) as tmp:
                with tmp.open("wb") as out:
                    for piece in pool.map(part,requests):
                        out.write(piece.read_bytes())
                check(tmp,MODELS[m]["sha256"])
        check(target,MODELS[m]["sha256"])
        print(m,"verified",flush=True)
