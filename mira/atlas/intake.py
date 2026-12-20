"""CC BY-NC 4.0 MAABench. Separate supervised study, private only."""
import subprocess,hashlib
from mira.single.maa_source import URL
from mira.single.data import ROOT,direct,ensure,digest
from mira.storage import staging

BASE=ROOT/"data/atlas-research"
FILES={"id":(243787992,"ee21fda964c4d76442516875d8b552fc4ac22960f5575bcbf6c63f9b88a60998"),
       "domain":(10684554,"2bbeef7ecfd30cc9428d51e2b06b49c1164d1de1dda38a6b869eb8cdfef2ec7f")}


def source(name,download=False):
    size,h=FILES[name]
    path=direct(BASE/f"maabench_{name}.jsonl")
    if download and not path.exists():
        with staging(path) as tmp:
            subprocess.run(["curl.exe","-q","-fsSL","--proto","=https","--retry","2","--max-time","600",
                "--max-filesize",str(size),URL+path.name,"-o",str(tmp)],check=True)
            ensure(tmp.stat().st_size==size and digest(tmp)==h,"upstream drift")
    ensure(path.stat().st_size==size and digest(path)==h,"source drift")
    return path


if __name__=="__main__":
    direct(BASE).mkdir(exist_ok=True)
    for name in FILES:
        print(source(name,True).name)
