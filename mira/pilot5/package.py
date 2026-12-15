"""Private archive of generated records only. No archive import, decompression to disk or execution."""
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json
from hashlib import sha256
from mira.storage import staging
from .collect import ROOT,file,REPAIR,digest,ensure,direct
from .bridge import BRIDGE
from .study import OUT,repaired,manifest
from .evidence import RECEIPT,LARGE
from .tasks import AUX


def package():
    repaired()
    ensure(file(OUT/"lock.json")==manifest(),"collection design")
    records={}
    expected={OUT:{"lock.json"},BRIDGE:{"lock.json"}|{f"{v}-{p}.json" for v in ("fp32","rounded") for p in AUX},
              REPAIR:set(file(ROOT/"reports/pilot5-repair.json")["hashes"])}
    bridge=file(ROOT/"reports/pilot5.json")["bridge"]["hashes"]
    ensure(bridge=={name:digest(direct(BRIDGE/name)) for name in expected[BRIDGE]},"bridge mismatch")
    for receipt,index in [(RECEIPT,"pilot5-index.json"),(LARGE,"pilot5-large-index.json")]:
        hashes=file(OUT.parent/index)
        expected[OUT].update(hashes)
        ensure(sha256(json.dumps(hashes,sort_keys=True).encode()).hexdigest()==file(receipt)["sha256"],"index drift")
        for k,h in hashes.items():
            ensure(k==direct(OUT/k).name and digest(OUT/k)==h,"record drift")
    for folder,count in [(OUT,1233),(BRIDGE,9),(REPAIR,49)]:
        paths=list(folder.glob("*.json"))
        ensure(len(paths)==count and {p.name for p in paths}==expected[folder],"grid incomplete")
        for p in paths:
            records[folder.name+"/"+p.name]=direct(p)
    for k in ["catalogue/pilot4.json","research/pilot5-protocol.md","research/pilot5-repair.md",
              "reports/pilot5-quality.json","reports/pilot5-repair.json","reports/pilot5-unknown-quality.json",
              "data/pilot5-index.json","data/pilot5-large-index.json"]:
        records[k]=direct(ROOT/k)
    ensure(len(records)<1400 and max(f.stat().st_size for f in records.values())<2000000 and
           sum(f.stat().st_size for f in records.values())<100000000,"record limits")
    index=json.dumps({k:digest(p) for k,p in records.items()},sort_keys=True).encode()
    name="MIRA-DB-pilot5-v1-"+sha256(index).hexdigest()[:12]+".zip"
    path=direct(ROOT/"data"/name)
    ensure(not path.exists(),"archive already exists")
    with staging(path) as tmp:
        with ZipFile(tmp,"w") as z:
            for k,p in sorted(records.items()):
                z.writestr(ZipInfo(k),p.read_bytes(),compress_type=ZIP_DEFLATED)
            z.writestr(ZipInfo("sha256.json"),index)
        ensure(tmp.stat().st_size<100000000,"compressed limit")
        with ZipFile(tmp) as z:
            ensure(len(z.infolist())==len(records)+1 and sum(i.file_size for i in z.infolist())<101000000,"archive limits")
            ensure(z.read("sha256.json")==index and all(sha256(z.read(k)).hexdigest()==h for k,h in json.loads(index).items()),"contents")
    print(name,digest(path),path.stat().st_size)


if __name__=="__main__":
    package()
