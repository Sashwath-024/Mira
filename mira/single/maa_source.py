"""Evaluation only. CC BY-NC 4.0. Never commit the raw files."""
import subprocess,hashlib
from .data import ROOT,direct,ensure,digest

BASE=ROOT/"data/maa-nc-eval"
URL="https://huggingface.co/datasets/ming9999/maabench/resolve/1d92517f263cf56a75424fd4bcdae504dd9a7770/"
FILES={"joint":(31489589,"285a1576718ffcdbd3093d957670173bcfad27fe75db6e11d18297cecaa07f48",1441),
       "version":(42553266,"1cab8bb8e1e141d4c2e675f1edefd6416012ec6865cfe001b937aacc0e80925c",1980)}


def source(name,download=False):
    size,h,_=FILES[name]
    path=direct(BASE/f"maabench_{name}.jsonl")
    if download and not path.exists():
        raw=subprocess.run(["curl.exe","-q","-fsSL","--proto","=https","--retry","2","--max-time","150",
            "--max-filesize",str(size),URL+path.name],stdout=subprocess.PIPE,check=True).stdout
        ensure(len(raw)==size and hashlib.sha256(raw).hexdigest()==h,"upstream drift")
        with path.open("xb") as f:
            f.write(raw)
    ensure(path.stat().st_size==size and digest(path)==h,"source drift")
    return path


if __name__=="__main__":
    direct(BASE).mkdir(exist_ok=True)
    for name in FILES:
        print(source(name,True).name)
