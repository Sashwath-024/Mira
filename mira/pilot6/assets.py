"""Resume pinned HTTPS range downloads. Check both parts of sharded weights."""
from concurrent.futures import ThreadPoolExecutor
import subprocess
from mira.pilot2.assets import check
from mira.storage import direct,staging
from mira.plan import ROOT

STORE=ROOT/"data/pilot6-models"
BLOCK=32*1024**2
SHARDS=[dict(repo="Qwen/Qwen2.5-7B-Instruct-GGUF",revision="bb5d59e06d9551d752d08b292a50eb208b07ab1f",
             label="Qwen7B",license="Apache-2.0",file=f"qwen2.5-7b-instruct-q4_k_m-0000{i}-of-00002.gguf",size=size,sha256=h)
        for i,size,h in [(1,3993201344,"dfce12e3862a5283ccfb88221b48480e58745165de856439950d0f22590580db"),
                         (2,689872288,"539cf93f78e887edea1c04e2d7d8cdaca9d01dae9c9025bcb8accbe29df3d72a")]]
TINY=dict(repo="TheBloke/TinyLlama-1.1B-Chat-v1.0-GGUF",revision="52e7645ba7c309695bec7ac98f4f005b139cf465",
          label="TinyLlama",license="Apache-2.0",file="tinyllama-1.1b-chat-v1.0.Q4_K_M.gguf",size=668788096,
          sha256="9fecc3b3cd76bba89d504f29b616eedf7da85b96540e490ca5824d3f7d2776a0")


def piece(job):
    src,i=job
    path=direct(STORE/(src["sha256"][:10]+"-"+str(i)))
    end=min(src["size"],i+BLOCK)
    if not path.exists() or path.stat().st_size!=end-i:
        with staging(path) as tmp:
            subprocess.run(["curl.exe","-q","--fail","--silent","--show-error","--location","--proto","=https",
                "--range",f"{i}-{end-1}","--max-time","450","--retry","4","-o",str(tmp),
                "https://huggingface.co/{repo}/resolve/{revision}/{file}?download=true".format(**src)],check=True)
            if tmp.stat().st_size!=end-i:
                raise ValueError("range mismatch")
    return path


if __name__=="__main__":
    direct(STORE).mkdir(exist_ok=True)
    for src in SHARDS+[TINY]:
        target=direct(STORE/src["file"])
        if not target.exists():
            with ThreadPoolExecutor(10) as pool,staging(target) as tmp:
                with tmp.open("wb") as f:
                    for j,p in enumerate(pool.map(piece,[(src,i) for i in range(0,src["size"],BLOCK)]),1):
                        f.write(p.read_bytes())
                        if j%20==0:
                            print(j,"parts",flush=True)
                check(tmp,src["sha256"])
        check(target,src["sha256"])
        print(src["file"],"verified",flush=True)
