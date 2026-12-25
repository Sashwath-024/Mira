"""Study 975: number lists that are not in the Dubias reference file, split before any was scored.

ModelTrace (github.com/xqy2006/ModelTrace, MIT, commit 9dfc8ae9e6a1) collected GPT through a Codex
subscription and Claude through another reseller, with the same kind of question. Half of its prompt
settings are for development, half are the final test. The accepted replies in the Dubias raw
collection archives that never reached its files are test only.
"""
import glob,io,json,os,re,tarfile
from collections import defaultdict
from pathlib import Path
from . import screen973 as q,test974 as t

TEST_ENV={"environment-03","environment-04","environment-07","environment-08","environment-11","environment-12"}
TEST_WEB={"04","05","06"}
def reserved(condition):return condition in TEST_ENV or (condition.startswith("web-") and condition[-2:] in TEST_WEB)

def seen(dubias):
    """Every list already in the reference file, its earlier versions or the 974 test."""
    s={tuple(a) for *_,n,x in t.rows((Path(dubias)/t.REF).read_text(encoding="utf-8")) if (a:=t.usable(x,n))}
    for d in (t.held(dubias),t.retired(dubias)):s|={tuple(a) for v in d.values() for a in v}
    return s

def modeltrace(repo,skip,part):
    """(model, thinking level, prompt setting) -> new lists. part is "dev" or "test"."""
    out=defaultdict(list);skip=set(skip)
    for f in ("gpt","claude"):
        for l in (Path(repo)/f"data/{f}_reference.jsonl").read_text(encoding="utf-8").splitlines():
            r=json.loads(l)
            if reserved(r["condition_id"])!=(part=="test"):continue
            a=t.usable(r["text"] or "",r["requested_count"])
            if a and tuple(a) not in skip:
                skip.add(tuple(a));out[t.label(r["model_id"]),str(r.get("reasoning_effort") or r.get("effort")),r["condition_id"]].append(a)
    return out

def archives(folder,skip):
    """Accepted replies in the raw collection archives (test only). Members are read in memory, never unpacked."""
    import zstandard
    out=defaultdict(list);skip=set(skip)
    for f in sorted(glob.glob(str(Path(folder)/"*.tar.zst"))):
        with open(f,"rb") as h:tar=tarfile.open(fileobj=io.BytesIO(zstandard.ZstdDecompressor().stream_reader(h).read()))
        for m in tar:
            if not m.isfile() or not re.search(r"/attempts/.*\.json$",m.name) or m.size>5_000_000:continue
            j=json.load(tar.extractfile(m))
            if not isinstance(j,dict) or j.get("status")!="accepted" or not isinstance(j.get("text"),str) or not j.get("response_model"):continue
            task=j.get("task") or {};a=t.usable(j["text"],task.get("expected_count") or 300)
            if a and tuple(a) not in skip:skip.add(tuple(a));out[t.label(j["response_model"]),os.path.basename(f)[:-8],str(task.get("condition"))].append(a)
    return out

if __name__=="__main__":
    import sys
    from collections import Counter
    dubias,trace,folder=sys.argv[1:];s=seen(dubias)
    for n,d in (("dev",modeltrace(trace,s,"dev")),("test",modeltrace(trace,s,"test")),("archives, test",archives(folder,s))):
        c=Counter()
        for (m,*_),v in d.items():c[m]+=len(v)
        print(n,sum(c.values()),dict(c))
