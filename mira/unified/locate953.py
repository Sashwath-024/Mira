"""Select candidate groups by response model values, without reading answers."""
from . import locate950 as loc,project950 as prev
from .locate950 import ag,ensure,ROOT,work,np,file,digest,threadpool_limits,h,arrow,src,ThreadPoolExecutor
import subprocess
REPORT=ROOT/"reports/locate953.json"

def lookup():
    ensure(digest(ag.LABELS)==file(ag.META)["sha"],"lookup")
    with np.load(ag.LABELS,allow_pickle=False) as a:
        return {k.decode():m.decode() for k,m in zip(a["keys"],a["labels"])}

def inventory():
    return [r for r in ag.tree() if r["path"].startswith("agent_session_logs/")]

def main():
    labels=lookup()
    pa,pq=arrow()
    rows=inventory()
    used={p[1] for p in file(prev.REPORT)["pins"]}
    todo=[(i,[j for j,c in g if c]) for i,g,s in file(loc.REPORT) if
          any(c for j,c in g) and rows[i]["lfs"]["oid"] not in used]
    ensure(sum(393216+70000*len(gs) for i,gs in todo)<90000000,"budget")
    def scan(pair):
        i,groups=pair
        r=rows[i]
        counts=ag.Counter()
        try:
            tail=loc.block(r,r["size"]-393216,393216)
            meta=pq.ParquetFile(pa.BufferReader(b"PAR1"+tail),thrift_string_size_limit=4000000,thrift_container_size_limit=150000).metadata
            def values(j,k,path):
                c=meta.row_group(j).column(k)
                ensure(c.path_in_schema==path and 0<c.total_compressed_size<=35000,"column")
                start=c.dictionary_page_offset or c.data_page_offset
                b=loc.block(r,start,c.total_compressed_size)
                f=pq.ParquetFile(loc.View(r["size"],start,b,tail),metadata=meta)
                return f.reader.read_row_group(j,column_indices=[k],use_threads=False).column(0).combine_chunks().field(0).to_pylist()
            for j in groups:
                models=values(j,70,"data.model")
                valid={m:ag.model(m) for m in set(models)}
                if not set(valid.values()).intersection(src.TARGETS):continue
                ids=values(j,0,"session.id")
                for sid,m in zip(ids,models,strict=True):
                    if valid[m] in src.TARGETS and sid and labels.get(h("950/"+sid))==valid[m]:counts[valid[m]]+=1
            return [i,counts,"ok"]
        except (OSError,ValueError,subprocess.SubprocessError) as e:return [i,counts,type(e).__name__]
    found=[]
    print(len(todo),flush=True)
    with ThreadPoolExecutor(4) as pool:
        for j,r in enumerate(pool.map(scan,todo)):
            found.append(r)
            if r[1] or j%25==0:print(r,flush=True)
    ag.record(REPORT,found)

if __name__=="__main__":
    with threadpool_limits(1):work.guarded(main)
