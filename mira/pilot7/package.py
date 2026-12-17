"""Create a bounded, local-only response archive. Never extract external input."""
from hashlib import sha256
import json
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from mira.storage import staging
from .resume import design
from .collect import ROOT,OUT,batch,schedule,file,save,ensure,direct,digest,REPAIR
from .data import INDEX,QUALITY


def package():
    index=file(INDEX)
    h=sha256(json.dumps(index,sort_keys=True).encode()).hexdigest()
    ensure(h==file(QUALITY)["sha256"]==file(ROOT/"reports/pilot7.json")["dataset"],"receipt")
    ensure(file(OUT/"lock.json")==design(),"lock")
    names={"lock.json"}|{f"identity-{m}.json" for m in range(15)}|{batch(m,p).name for m,g,ps in schedule() for p in ps}
    ensure(set(index)==names=={p.name for p in direct(OUT).iterdir()} and len(names)==1008,"membership")
    sources={OUT.name+"/"+name:direct(OUT/name) for name in names}
    for name in ("data/pilot7-repair/attempts.json","data/pilot7-repair/lock.json","data/pilot7-index.json",
                 "reports/pilot7-quality.json","reports/pilot7-repair.json","research/pilot7-protocol.md",
                 "research/pilot7-analysis.md"):
        sources[name]=direct(ROOT/name)
    ensure(len(sources)==1015 and all(p.is_file() and p.stat().st_size<2500000 for p in sources.values())
           and sum(p.stat().st_size for p in sources.values())<64000000,"bounds")
    manifest={k:digest(p) for k,p in sources.items()}
    ensure(all(manifest[OUT.name+"/"+k]==v for k,v in index.items())
           and manifest["data/pilot7-repair/attempts.json"]==file(REPAIR)["sha256"],"hash")
    target=direct(ROOT/"data"/f"MIRA-DB-pilot7-v1-{h[:12]}.zip")
    ensure(not target.exists(),"archive exists")
    with staging(target) as tmp:
        with ZipFile(tmp,"w") as z:
            for k,p in sorted(sources.items()):
                raw=direct(p).read_bytes()
                ensure(len(raw)<2500000 and sha256(raw).hexdigest()==manifest[k],"source changed")
                z.writestr(ZipInfo(k),raw,compress_type=ZIP_DEFLATED)
            z.writestr(ZipInfo("manifest.json"),json.dumps(manifest,sort_keys=True).encode())
        ensure(tmp.stat().st_size<64000000,"compressed")
        with ZipFile(tmp) as z:
            ensure(len(z.infolist())==1016 and sum(i.file_size for i in z.infolist())<65000000,"expanded")
            ensure(json.loads(z.read("manifest.json"))==manifest and
                   all(sha256(z.read(k)).hexdigest()==v for k,v in manifest.items()),"contents")
    receipt=dict(name=target.name,bytes=target.stat().st_size,sha256=digest(target))
    save(ROOT/"reports/pilot7-archive.json",receipt)
    print(receipt)


if __name__=="__main__":
    package()
