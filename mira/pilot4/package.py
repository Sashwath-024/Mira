"""Package only the verified private collection. Never extract generated code."""
import json
import zipfile
from hashlib import sha256
from mira.storage import staging,direct
from .collect import DATA,ROOT,CAT,CONFIG,digest
from .read import read,ensure as require


def bundle():
    _,summary,files=read()
    path=direct(ROOT/"data"/("MIRA-DB-pilot4-v1-"+summary["sha256"][:12]+".zip"))
    manifest={"records/"+k:v for k,v in files.items()}
    extras={"audit.json":json.dumps(summary,sort_keys=True,indent=2).encode(),
            "configs/pilot4.json":CONFIG.read_bytes(),"catalogue/pilot4.json":CAT.read_bytes(),
            "protocol.md":(ROOT/"research/pilot4-protocol.md").read_bytes(),
            "README.txt":b"Private research development data. Do not distribute or execute outputs. Filenames encode zero-based source, environment and panel. Each list contains attempts for one cell. Attempt id = source, panel, diagnostic (tasks.json), draw, variant A=0 or B=1. Include all attempts for accounting. See audit.json for excluded evidence. text is the response. All other fields are private provenance, settings, timing and prompts."}
    manifest.update({k:sha256(v).hexdigest() for k,v in extras.items()})
    extras["manifest.json"]=json.dumps(manifest,sort_keys=True).encode()
    if path.exists():
        raise FileExistsError("existing archive preserved")
    require(len(manifest)<320,"record count")
    with staging(path) as tmp:
        with zipfile.ZipFile(tmp,"w") as z:
            for name in sorted([*manifest,"manifest.json"]):
                data=extras[name] if name in extras else direct(DATA/name.split("/")[1]).read_bytes()
                require(len(data)<8_000_000,"unexpected record size")
                z.writestr(zipfile.ZipInfo(name),data,compress_type=zipfile.ZIP_DEFLATED)
        with zipfile.ZipFile(tmp) as z:
            require(len(z.infolist())==len(manifest)+1 and sum(i.file_size for i in z.infolist())<128_000_000,
                    "unexpected archive")
            require(z.testzip() is None and all(sha256(z.read(k)).hexdigest()==v for k,v in manifest.items()),
                    "archive mismatch")
    print(path,digest(path))


if __name__=="__main__":
    bundle()
