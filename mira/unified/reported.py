"""Single-project session metadata only. Never use these labels to fit."""
from collections import defaultdict,Counter
from .matched import (hf,HF,get,quote,hashlib,pi,ROOT,file,save,ensure,work,h,json,
                      re,clean,predict,np,xlogy,refit,TARGETS,ThreadPoolExecutor,threadpool_limits)
SOURCE="jomasego/neurips-2026-exploring-starts-trace"
REV="9c2a9e9fa24e0941a2fca60846f00c30ffe7a483"
REPORT=ROOT/"reports/reported939.json"

def fetch(item):
    p,n,key=item
    b=get(HF+"datasets/"+SOURCE+"/resolve/"+REV+"/"+quote(p),n)
    ensure(len(b)==n,"length")
    if len(key)==64:ensure(hashlib.sha256(b).hexdigest()==key,"digest")
    else:pi.verify(b,key)
    return b

def project(data,sid,n,stats):
    if len(data)!=n or not all(x.get("session")==sid for x in data):return "mapping"
    c=Counter(x.get("role") for x in data)
    if c["assistant"]!=stats.get("kept: assistant message",0) or c["user"]!=stats.get("kept: user message",0):return "counts"
    if c["assistant"]!=1 or c["user"]!=1:return "ambiguous"
    if data[-1]["role"]!="assistant" or data[0]["role"]!="user":return "ending"
    if set(c)-{"assistant","user","tool_call","tool_result"} or c["tool_call"]!=c["tool_result"]:return "tools"
    if any("retry" in k.lower() and v for k,v in stats.items()):return "retry"
    u=data[0].get("text")
    t=clean(data[-1].get("text"))
    if not isinstance(u,str) or not u.strip() or not t:return "filtered"
    return h(" ".join(u.casefold().split())),t

def main():
    items={x["path"]:(x["path"],x["size"],x.get("lfs",x)["oid"]) for x in hf("/"+SOURCE+"/tree/"+REV+"?recursive=true") if x["type"]=="file"}
    ensure(sum(a[1] for a in items.values())<10000000,"budget")
    card=fetch(items["README.md"]).decode()
    stats=json.loads(fetch(items["export_stats.json"]))
    mapping={}
    for line in card.splitlines():
        fields=[x.strip().strip(chr(96)) for x in line.split("|")]
        if len(fields)<7 or not fields[1].endswith(".jsonl"):continue
        p=fields[1]
        m=fields[3].split()[0]
        name=work.release(m) or ("fern-0.1" if m=="fern-0.1" else "")
        ensure(name and p not in mapping and re.fullmatch(r"[\w.-]+\.jsonl",p),"mapping")
        mapping[p]=name,int(fields[5])
    ensure(len(mapping)==133 and set(mapping)=={k for k in items if k.endswith(".jsonl")}=={k+".jsonl" for k in stats},"sessions")
    def read(p):
        data=[json.loads(l) for l in fetch(items[p]).splitlines() if l.strip()]
        sid=p[:-6]
        return project(data,sid,mapping[p][1],stats[sid])
    rows=[]
    audit=defaultdict(Counter)
    with ThreadPoolExecutor(4) as pool:
        for p,r in zip(mapping,pool.map(read,mapping)):
            m=mapping[p][0]
            if isinstance(r,str):audit[m][r]+=1
            else:
                audit[m]["eligible"]+=1
                rows.append((m,*r))
    print(audit,flush=True)
    groups=defaultdict(set)
    for m,g,t in rows:groups[g].add(m)
    paired={g for g in groups if len(groups[g])>1}
    out=dict(source=SOURCE,revision=REV,manifest=h(json.dumps(items)),audit=audit,
        matched_groups=len(paired),matched_labels=Counter(m for m,g,t in rows if g in paired),
        duplicates=len(rows)-len({exkey(t) for _,_,t in rows}),eligible=len(rows))
    if rows:
        for k,z in predict([t for m,g,t in rows]).items():
            meta=file(refit.REPORT)["pi"][k]
            result=out[k]={}
            for m in sorted(set(r[0] for r in rows)):
                ix=np.array([r[0]==m for r in rows])
                hit=np.array([TARGETS[j]==m for j in z.argmax(1)])
                r=result[m]=dict(n=int(ix.sum()),known=m in TARGETS,correct=int((ix&hit).sum()))
                for mode,v in [("maximum",z.max(1)),("entropy",xlogy(z,z).sum(1))]:
                    take=ix&(v>=meta[mode]["cut"])
                    r[mode]=[int(take.sum()),int((hit&take).sum())]
    print(len(rows),len(paired),out["duplicates"])
    if REPORT.exists():ensure(file(REPORT)==out,"replay")
    else:save(REPORT,out)

def exkey(t):
    return h(" ".join(t.casefold().split()))

if __name__=="__main__":
    with threadpool_limits(1):work.guarded(main)
