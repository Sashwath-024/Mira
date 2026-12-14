"""Package only the verified private collection. Never extract generated code."""
import json
import zipfile
from hashlib import sha256
from mira.storage import staging,direct
from .collect import DATA,ROOT,MANIFEST,CONFIG,digest
from .evidence import read,require


def bundle():
    _,summary,files=read()
    path=direct(ROOT/"data"/("MIRA-DB-pilot3-v1-"+summary["digest"][:12]+".zip"))
    manifest={"records/"+k:v for k,v in files.items()}
    extras={"audit.json":json.dumps(summary,sort_keys=True,indent=2).encode(),
            "configs/pilot3.json":CONFIG.read_bytes(),"catalogue/models.json":MANIFEST.read_bytes(),
            "protocol.md":(ROOT/"research/pilot3-protocol.md").read_bytes(),
            "README.txt":b"Private research development data. Do not distribute or execute outputs. Cells in filename order are zero-based source (see catalogue), panel, intervention (see prompts.json), variant A=0 or B=1, and generation allowance. text is the response. All other fields are private provenance, settings, timing and prompts."}
    manifest.update({k:sha256(v).hexdigest() for k,v in extras.items()})
    extras["manifest.json"]=json.dumps(manifest,sort_keys=True).encode()
    with staging(path) as tmp:
        with zipfile.ZipFile(tmp,"w") as z:
            for name in sorted([*manifest,"manifest.json"]):
                data=extras[name] if name in extras else direct(DATA/name.split("/")[1]).read_bytes()
                z.writestr(zipfile.ZipInfo(name),data,compress_type=zipfile.ZIP_DEFLATED)
        with zipfile.ZipFile(tmp) as z:
            require(z.testzip() is None and all(sha256(z.read(k)).hexdigest()==v for k,v in manifest.items()),
                    "archive mismatch")
    print(path,digest(path))


if __name__=="__main__":
    bundle()
