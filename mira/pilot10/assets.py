"""Range-resumable, digest-pinned checkpoint acquisition."""
from concurrent.futures import ThreadPoolExecutor
import subprocess
from mira.pilot2.assets import ROOT,direct,staging,check
SRC=dict(label="OSS20B",repo="ggml-org/gpt-oss-20b-GGUF",revision="41e8a94d15d62070b36cf4553a0250717ecf46b8",
    file="gpt-oss-20b-MXFP4.gguf",size=12109566624,sha256="27cd6c432c7672cb812a92f611cf3ba7bbc35928262bb1e1253ff4ee6ae35901")
STORE=ROOT/"data/pilot10-models"
PATH=STORE/SRC["file"]
BLOCK=8*1024**2


def part(i):
    end=min(i+BLOCK,SRC["size"])
    p=direct(STORE/f"block-{i}")
    if p.exists() and p.stat().st_size==end-i:
        return p
    with staging(p) as tmp:
        with tmp.open("wb") as f:
            for attempt in range(15):
                start=i+f.tell()
                r=subprocess.run(["curl.exe","-q","-fsSL","--proto","=https","--retry","2","--max-time","180",
                    "--range",f"{start}-{end-1}","--max-filesize",str(end-start),
                    "https://huggingface.co/{repo}/resolve/{revision}/{file}?download=true".format(**SRC)],stdout=subprocess.PIPE)
                if r.returncode in (0,18,28,56) and len(r.stdout)<=end-start:
                    f.write(r.stdout)
                if f.tell()==end-i:
                    break
            else:
                raise ValueError(i)
    return p


if __name__=="__main__":
    direct(STORE).mkdir(exist_ok=True)
    if not direct(PATH).exists():
        with ThreadPoolExecutor(7) as pool,staging(PATH) as tmp:
            with tmp.open("wb") as out:
                for j,p in enumerate(pool.map(part,range(0,SRC["size"],BLOCK))):
                    out.write(p.read_bytes())
                    if j%100==0:
                        print(j,flush=True)
            check(tmp,SRC["sha256"])
    check(PATH,SRC["sha256"])
    print("verified")
