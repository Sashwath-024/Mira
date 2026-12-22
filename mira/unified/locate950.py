"""Locate recent blocks using only date bounds and session metadata."""
import io,subprocess
from concurrent.futures import ThreadPoolExecutor
from . import agent950 as ag
from .agent950 import ensure,ROOT,ex,work,np,file,digest,threadpool_limits,h,arrow,src

REPORT=ROOT/"reports/locate950.json"

def block(r,start,n):
    ensure(0<=start and start+n<=r["size"] and 0<n<=410000,"range")
    b=subprocess.check_output(["curl.exe","-q","-fsSL","--proto","=https","--max-time","40","--max-filesize",
        str(n),"--range",f"{start}-{start+n-1}",ag.BASE+r["path"]],stderr=subprocess.DEVNULL)
    ensure(len(b)==n,"length")
    return b

class View(io.RawIOBase):
    def __init__(self,n,start,data,tail):
        self.pos=0
        self.size=n
        self.parts=((start,data),(n-len(tail),tail))
    def readable(self):return True
    def seekable(self):return True
    def tell(self):return self.pos
    def seek(self,i,w=0):
        self.pos=i+[0,self.pos,self.size][w]
        return self.pos
    def read(self,n=-1):
        for start,data in self.parts:
            i=self.pos-start
            if 0<=i and i+n<=len(data):
                self.pos+=n
                return data[i:i+n]
        raise ValueError("unrequested range")

def main():
    pa,pq=arrow()
    rows=[r for r in ag.tree() if r["path"].startswith("agent_session_logs/")]
    ensure(len(rows)==505 and digest(ag.LABELS)==file(ag.META)["sha"],"grid")
    with np.load(ag.LABELS,allow_pickle=False) as a:
        labels={k.decode():m.decode() for k,m in zip(a["keys"],a["labels"]) if m.decode() in src.TARGETS}
    def scan(i):
        r=rows[i]
        out=[]
        try:
            tail=block(r,r["size"]-393216,393216)
            meta=pq.ParquetFile(pa.BufferReader(b"PAR1"+tail),thrift_string_size_limit=4000000,thrift_container_size_limit=150000).metadata
            for j in range(meta.num_row_groups):
                group=meta.row_group(j)
                date=group.column(66)
                ensure(date.path_in_schema=="data.created","schema")
                if not date.statistics or str(date.statistics.max)[:10]<"2026-09-01":continue
                c=group.column(0)
                ensure(c.path_in_schema=="session.id" and c.total_compressed_size<=35000,"schema")
                start=c.dictionary_page_offset or c.data_page_offset
                b=block(r,start,c.total_compressed_size)
                f=pq.ParquetFile(View(r["size"],start,b,tail),metadata=meta)
                ids=f.reader.read_row_group(j,column_indices=[0],use_threads=False).column(0).combine_chunks().field(0).unique().to_pylist()
                counts=ag.Counter(labels.get(h("950/"+s)) for s in ids if s)
                counts.pop(None,None)
                out.append([j,counts])
            return [i,out,"ok"]
        except (ValueError,OSError,subprocess.SubprocessError) as e:return [i,out,type(e).__name__]
    data=[]
    ensure(len(labels)==sum(n for m,n in file(ag.META)["counts"].items() if m in src.TARGETS)>0,"labels")
    with ThreadPoolExecutor(6) as pool:
        for i,r in enumerate(pool.map(scan,range(0,len(rows),4))):
            data.append(r)
            if i%40==0:
                print(i,ag.Counter(a[2] for a in data),sum(c for _,g,_ in data for j,t in g for k,c in t.items() if k.startswith("gpt-")),flush=True)
    ag.record(REPORT,data)

if __name__=="__main__":
    with threadpool_limits(1):work.guarded(main)
