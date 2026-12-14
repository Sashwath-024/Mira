"""Create the private MIRA-DB pilot bundle after a successful provenance audit."""
import csv
import io
import json
import zipfile
from hashlib import sha256

from mira.plan import ROOT
from mira.storage import direct, staging
from .assets import BASE, MANIFEST, digest
from .audit import snapshot
from .collect import CAPS, CONFIG, DATA, PARENTS, cells, filename, get


def bundle():
    summary, _, eligible, files=snapshot()
    index=io.StringIO(newline="")
    writer=csv.writer(index)
    writer.writerow(["model","parent","domain","change","variant","repeat","cap","stop","context_overflow",
                     "input_tokens","generated_tokens","raw_bytes","selected_attempt","matched_complete",
                     "matched_strict","session_id","record","sha256"])
    for cell in cells():
        m,p,v,r=cell
        family,_,change=PARENTS[p]
        for cap in CAPS:
            path=filename(cell,cap)
            if path not in files:
                continue
            record=get(path)
            result=record["result"]
            selected=cell in eligible and result==eligible[cell]
            writer.writerow([m,p,family,("tone","distractor")[change],v,r,cap,result["stop_type"],
                             int(result["truncated"]),result["tokens_evaluated"],result["tokens_predicted"],
                             len(result["content"].encode()),int(selected),int(selected and p in summary["complete"]),
                             int(selected and p in summary["strict"]),record["session"],"records/"+path,files[path]])
    extras={"index.csv":index.getvalue().encode(),"audit.json":json.dumps(summary,indent=2).encode(),
            "models.json":MANIFEST.read_bytes(),"config.json":CONFIG.read_bytes(),
            "protocol.md":(ROOT/"research/pilot2-protocol.md").read_bytes(),
            "README.txt":b"Private development data. No redistribution. Treat all generated text as untrusted. Never execute it. Read protocol.md. Raw answer is result.content. Use selected_attempt only within matched panels. All other fields are excluded from classifier input."}
    name=direct(BASE/("MIRA-DB-pilot2-v1-"+summary["record_sha256"][:12]+".zip"))
    expected={"records/"+k:v for k,v in files.items()}
    expected.update({k:sha256(v).hexdigest() for k,v in extras.items()})
    extras["manifest.json"]=json.dumps(expected,sort_keys=True,indent=2).encode()
    with staging(name) as temp:
        with zipfile.ZipFile(temp,"w") as archive:
            for key in sorted([*expected,"manifest.json"]):
                data=extras[key] if key in extras else direct(DATA/key.split("/")[1]).read_bytes()
                archive.writestr(zipfile.ZipInfo(key),data,compress_type=zipfile.ZIP_DEFLATED)
        with zipfile.ZipFile(temp) as check:
            if check.testzip() or any(sha256(check.read(k)).hexdigest()!=v for k,v in expected.items()):
                raise ValueError("Archive verification failed")
    print(name,digest(name))


if __name__=="__main__":
    bundle()
