"""No archive extraction. Count only visible, labeled terminal assistant text."""
import subprocess,hashlib,re,zlib
from collections import Counter
from . import bounded as b,work,matched
from .survey import hf,HF
from .work import ROOT,save,file,ensure
from urllib.parse import quote
REPORT=ROOT/"reports/halo940.json"
PINS=dict(x.split() for x in """DevMortimer/warden-omen-v2-trajectories 5204ff1c6367ba69f66e250554c8f7a4cbb9e10a
naazimsnh02/blender-bpy-trajectories fb3c30bc5d4235bba96f7e9c1fa46183a9db3aab
WhitehatD/cortex-trajectories fed2136ceac0e4fb20138a04f2d46fd788c63f70
sidsri06/halo-patch-replay-trajectories 0884f9c3d14b12ab8793108bfbf787284b203d83
achen2089/halo-competition-trajectories d734b4d0ccaf558cd44bf9fe4d4f2d89e2f996f8
honest-coder-team/gemma4-honest-coder-trajectories 86db50f98b8be43bdbbbdfeb6c51e6f7251e61c5""".splitlines())

def read(k,v,a):
    url=HF+"datasets/"+k+"/resolve/"+v+"/"+quote(a["path"])
    n=a["size"]
    raw=subprocess.check_output(["curl.exe","-q","-fsSL","--proto","=https","--max-time","120",
            "--max-filesize",str(n),url],timeout=130,stderr=subprocess.DEVNULL)
    b.check(len(raw)==n and hashlib.sha256(raw).hexdigest()==a["lfs"]["oid"],"digest")
    data,parts=b.entries(raw)
    b.check(sum(data.count(b"\n",i,i+n)+1 for i,n in parts)<=150000,"lines")
    counts=Counter()
    seen=set()
    rows=[]
    for i,n in parts:
        for r in b.records(data,i,n):
            counts["records"]+=1
            m=r.get("message")
            if not isinstance(m,dict) or m.get("role")!="assistant":continue
            name=work.release(m.get("model"))
            if not name:counts["unknown"]+=1;continue
            counts[name+"/assistant"]+=1
            if m.get("stopReason",m.get("stop_reason")) not in ("stop","end_turn"):continue
            if m.get("tool_calls") or m.get("toolCalls") or r.get("isSidechain"):continue
            t=work.visible(m.get("content"))
            if not t:continue
            t=matched.clean(t)
            if t and name in work.TARGETS:
                token=matched.ex.token(t)
                if token not in seen:rows.append((name,token))
                seen.add(token)
    return counts,rows

def main():
    size=0
    result={}
    seen=set()
    for k,v in PINS.items():
        totals=Counter()
        audit=Counter()
        labels=Counter()
        pins=[]
        try:
            files=hf("/"+k+"/tree/"+v+"?recursive=true")
        except subprocess.SubprocessError:
            result[k]=dict(rev=v,audit={"metadata_unavailable":1})
            continue
        for a in files:
            if not a["path"].endswith(".tar.gz"):continue
            n=a["size"]
            if not (0<n<=32000000 and "lfs" in a and size+n<=350000000):
                audit["scope"]+=1
                continue
            pins.append(a["lfs"]["oid"])
            size+=n
            try:
                counts,rows=read(k,v,a)
            except (ValueError,TypeError,KeyError,zlib.error,subprocess.SubprocessError,RecursionError) as exc:
                reason=str(exc) if type(exc)==ValueError and re.fullmatch("[a-z ]{1,16}",str(exc)) else type(exc).__name__
                audit[reason]+=1
                continue
            audit["accepted"]+=1
            totals.update(counts)
            for name,token in rows:
                if token not in seen:labels[name]+=1
                seen.add(token)
        result[k]=dict(rev=v,pins=pins,counts=totals,audit=audit,labels=labels)
        print(k,audit,labels,flush=True)
    if REPORT.exists():ensure(file(REPORT)==result,"replay")
    else:save(REPORT,result)
if __name__=="__main__":work.guarded(main)
