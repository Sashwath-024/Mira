"""Pinned public Apache-2.0 research checkpoint, HTTPS only."""
from concurrent.futures import ThreadPoolExecutor
import subprocess
from mira.pilot2.assets import check
from mira.storage import direct,staging
from mira.plan import ROOT

SOURCE=dict(label="Coder7B",repo="Qwen/Qwen2.5-Coder-7B-Instruct-GGUF",
    revision="13fb94bfda8c8cf22497dc57b78f391a9acb426a",license="Apache-2.0",
    file="qwen2.5-coder-7b-instruct-q4_k_m.gguf",
    sha256="509287f78cb4d4cf6b3843734733b914b2c158e43e22a7f4bf5e963800894d3c")
SIZE=4683073536
BLOCK=32*1024**2
STORE=ROOT/"data/pilot5-models"
TARGET=STORE/SOURCE["file"]


def piece(i):
    path=direct(STORE/str(i))
    end=min(SIZE,i+BLOCK)
    if not path.exists() or path.stat().st_size!=end-i:
        with staging(path) as tmp:
            subprocess.run(["curl.exe","-q","--fail","--silent","--show-error","--location","--proto","=https",
                "--range",f"{i}-{end-1}","--max-time","420","--retry","3","-o",str(tmp),
                "https://huggingface.co/{repo}/resolve/{revision}/{file}?download=true".format(**SOURCE)],check=True)
            if tmp.stat().st_size!=end-i:
                raise ValueError("range mismatch")
    return path


if __name__=="__main__":
    direct(STORE).mkdir(exist_ok=True)
    if not direct(TARGET).exists():
        with ThreadPoolExecutor(10) as pool,staging(TARGET) as tmp:
            with tmp.open("wb") as f:
                for j,p in enumerate(pool.map(piece,range(0,SIZE,BLOCK)),1):
                    f.write(p.read_bytes())
                    if j%20==0:
                        print(j,"parts",flush=True)
            check(tmp,SOURCE["sha256"])
    check(TARGET,SOURCE["sha256"])
    print("verified")
