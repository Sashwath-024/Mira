"""Public CC BY AgentLogs. Join via irreversible local keys, never keep user text."""
import hashlib,re,sys
from collections import Counter
from . import team949 as team,transfer949 as run
from .team949 import ensure,ROOT,ex,work,np,features,save,file,digest,staging,threadpool_limits,h,arrow,src

SOURCE="risenlab/agentlogs"
REV="26d873c4774c19038b3bfe53acf5931bf5d5798f"
BASE=work.HF+"datasets/"+SOURCE+"/resolve/"+REV+"/"
META=ROOT/"reports/agent950-labels.json"
LABELS=ex.RUN/"lookup950.npz"

def tree():
    return work.hf("/"+SOURCE+"/tree/"+REV+"?recursive=true")

def reader(r):
    ensure(re.fullmatch(r"agent_session(?:s|_logs)/part_\d+_of_\d+.parquet",r["path"])
           and 0<r["size"]<220000000,"scope")
    b=work.get(BASE+r["path"],r["size"])
    ensure(len(b)==r["size"] and hashlib.sha256(b).hexdigest()==r["lfs"]["oid"],"digest")
    pa,pq=arrow()
    f=pq.ParquetFile(pa.BufferReader(b),thrift_string_size_limit=4000000,thrift_container_size_limit=150000)
    ensure(f.metadata.num_rows<=500000 and sum(f.metadata.row_group(i).total_byte_size
           for i in range(f.num_row_groups))<1900000000,"bounds")
    return f

def model(m):
    if not isinstance(m,str):return
    m=m.removeprefix("sweagent-capi:")
    m=re.sub(r"^(claude-[a-z]+-[45])\.(\d)$",r"\1-\2",m)
    return work.release(m)

def persist(path,**items):
    if not path.exists():
        with staging(path) as tmp:
            with tmp.open("wb") as f:np.savez_compressed(f,**items)
    with np.load(path,allow_pickle=False) as a:
        for k,x in items.items():np.testing.assert_array_equal(a[k],x)

def record(path,result):
    if path.exists():ensure(file(path)==result,"replay")
    else:save(path,result)

def metadata():
    files=[a for a in tree() if a["path"].startswith("agent_sessions/")]
    ensure(len(files)==3 and sum(a["size"] for a in files)<250000000,"budget")
    labels={}
    for a in files:
        f=reader(a)
        for r in f.read(columns=["id","model"],use_threads=False).to_pylist():
            name=model(r["model"])
            if name and r["id"]:
                key=h("950/"+r["id"])
                ensure(key not in labels,"repeat")
                labels[key]=name
        print(len(labels),flush=True)
    persist(LABELS,keys=np.asarray(list(labels),dtype="S64"),labels=np.asarray(list(labels.values()),dtype="S64"))
    with np.load(LABELS,allow_pickle=False) as a:
        ensure(Counter(m.decode() for m in a["labels"])==Counter(labels.values()),"round trip")
    record(META,dict(source=SOURCE,revision=REV,sha=digest(LABELS),counts=Counter(labels.values()),
                     pins=[r["lfs"]["oid"] for r in files]))

if __name__=="__main__":
    with threadpool_limits(1):work.guarded(metadata)
