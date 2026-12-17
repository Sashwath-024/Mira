"""Pinned holdouts. Range recovery follows Pilot 6 with smaller fragments."""
import subprocess
from concurrent.futures import ThreadPoolExecutor
from mira.pilot2.assets import ROOT,direct,staging,check

STORE=ROOT/"data/pilot7-models"
BLOCK=8*1024**2
HOLD=[
dict(label="OLMo1B",repo="allenai/OLMo-2-0425-1B-Instruct-GGUF",revision="62f8c199538474c3e33ed5d7e0580abd66686a27",file="OLMo-2-0425-1B-Instruct-Q4_K_M.gguf",size=935515296,sha256="abd8187934a438fbf7cfff0a1de5b9d2793ce913f158794df1951dcba6c93cc6"),
dict(label="Falcon1B",repo="tiiuae/Falcon3-1B-Instruct-GGUF",revision="fc404df7cfbd32eaefbcbeb2079aba684e894d39",file="Falcon3-1B-Instruct-q4_k_m.gguf",size=1057044608,sha256="54a4d303f5fb238db640433a61a600e308bfbb40cca2d7b451092e247df46616"),
dict(label="Smol135",repo="bartowski/SmolLM2-135M-Instruct-GGUF",revision="09816acd5d99df7be770d85ea30822623dab342c",file="SmolLM2-135M-Instruct-Q4_K_M.gguf",size=105454432,sha256="2e8040ceae7815abe0dcb3540b9995eaa1fa0d2ca9e797d0a635ae4433c68c2d")]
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
    target=direct((STORE)/src["file"])
    if target.exists():
        check(target,src["sha256"])
        return
    with ThreadPoolExecutor(7) as pool,staging(target) as tmp:
        with tmp.open("wb") as f:
            for part in pool.map(ensure_part,[(src,i) for i in range(0,src["size"],BLOCK)]):
                f.write(part.read_bytes())
        check(tmp,src["sha256"])
    print(src["file"],"verified",flush=True)



if __name__=="__main__":
    direct(STORE).mkdir(exist_ok=True)
    for src in HOLD:
        finish(src)
