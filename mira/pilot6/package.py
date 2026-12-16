"""Create a bounded private archive only from preverified single-member paths."""
import json
from hashlib import sha256
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from mira.storage import staging
from .collect import ROOT,OUT,direct,file,digest,ensure,schedule,batch,design
from .data import INDEX,REPORT
from .bridge import OUT as BRIDGE,VERSIONS
from .tasks import AUX


def package():
    index=file(INDEX)
    r=file(ROOT/"reports/pilot6.json")
    ensure(r["dataset"]==file(REPORT)["sha256"]==sha256(json.dumps(index,sort_keys=True).encode()).hexdigest(),"receipt")
    ensure(file(OUT/"lock.json")==design(),"changed manifest")
    expected={"lock.json"}|{f"identity-{i}.json" for i in range(12)}|{batch(m,p,e).name for m,_,jobs in schedule(range(12)) for p,e in jobs}
    ensure(len(expected)==1413 and set(index)==expected,"membership")
    bridge=r["bridge"]["files"]
    ensure(set(bridge)=={"lock.json"}|{f"{v}-{p}.json" for v in VERSIONS for p in AUX},"bridge membership")
    sources={}
    for folder,hashes in ((OUT,index),(BRIDGE,bridge)):
        ensure(set(hashes)=={p.name for p in direct(folder).iterdir()},"unexpected source")
        for name,h in hashes.items():
            p=direct(folder/name)
            ensure(p.is_file() and p.stat().st_size<2500000 and digest(p)==h,"source")
            sources[folder.name+"/"+name]=p
    for name in ("research/pilot6-protocol.md","reports/pilot6-quality.json","data/pilot6-index.json"):
        sources[name]=direct(ROOT/name)
    ensure(len(sources)==1433 and sum(p.stat().st_size for p in sources.values())<128000000,"archive bounds")
    manifest={name:digest(p) for name,p in sources.items()}
    target=direct(ROOT/"data"/f"MIRA-DB-pilot6-v1-{r['dataset'][:12]}.zip")
    ensure(not target.exists(),"archive already exists")
    with staging(target) as tmp:
        with ZipFile(tmp,"w") as z:
            for name,p in sorted(sources.items()):
                z.writestr(ZipInfo(name),p.read_bytes(),compress_type=ZIP_DEFLATED)
            z.writestr(ZipInfo("manifest.json"),json.dumps(manifest,sort_keys=True).encode())
        ensure(tmp.stat().st_size<128000000,"compressed size")
        with ZipFile(tmp) as z:
            ensure(len(z.infolist())==1434 and sum(i.file_size for i in z.infolist())<129000000,"archive size")
            ensure(json.loads(z.read("manifest.json"))==manifest and all(sha256(z.read(k)).hexdigest()==v for k,v in manifest.items()),"archive contents")
    print(target.name,digest(target),target.stat().st_size)


if __name__=="__main__":
    package()
