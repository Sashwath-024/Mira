"""One, two, four or eight messages of one session, combined. Nothing is trained. See research/study971.md."""
import gzip,json,re,sys,zlib
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import Pool
import numpy as np
from . import collect966 as c6,collect969 as c9,collect970 as c7,roster962 as ro
from .collect965 import ROOT,ag,co
OUT=ROOT/"data/agent971";TEXT=OUT/"sessions971.jsonl.gz";REPORT=ROOT/"reports/session971.json";SIZES=(1,2,4,8);ORDERS=10

def clean(ms,seen):
    out={}
    for m in ms:
        if isinstance(m,str) and "<think" not in m and len(m)>=40:
            t=c6.tidy(m);k=co.ex.token(t) if t else ""
            if k and len(t)>=40 and k not in seen:out.setdefault(k,t)
    return list(out.values())

def program(job):
    repo,sha,p=job;d=zlib.decompressobj(31);rows=c6.lines(d.decompress(c6.fetch(repo,sha,p),80_000_000))
    return "program",p.split("/")[-1].split("__")[0],p.split("/")[1].split("__")[0],p,[r.get("text") for r in rows if r.get("kind")=="assistant" and r.get("content_type")!="thinking"]

def longtail():
    import pyarrow.parquet as pq
    for f in sorted(c7.OUT.glob("lt-*.parquet")):
        n=re.sub(r"-(?:high|max|xhigh|thinking)\.parquet$","",f.name[3:]);n={"claude-opus-5.5":"claude-opus-5-5","deepseek-v4.1-flash":"deepseek-v4.1-flash-1017"}.get(n,n)
        if n not in ro.KNOWN:continue
        rows=[r for b in pq.ParquetFile(f).iter_batches(64,columns=["trajectory_id","instance_id","trajectory"]) for r in b.to_pylist()];rows.sort(key=lambda r:ag.h("971/"+r["trajectory_id"]))
        for r in rows[:240]:yield "longtail",r["instance_id"],n,r["trajectory_id"],[e.get("content") for e in json.loads(r["trajectory"]).get("events") or [] if e.get("type") in ("assistant_message","final_message")]

def efe(job):
    import pyarrow.parquet as pq
    repo,sha,h,m,suite,p,n=job;out=[];q=pq.ParquetFile(c7.Remote(f"https://huggingface.co/datasets/{repo}/resolve/{sha}/{p}",n));j=int(ag.h("970/"+p)[:8],16)%q.num_row_groups
    label={"deepseek-v4.1-flash":"undated","kimi-3.1-pro":"kimi-k3.1-pro"}.get(m) or c6.release(m)
    if label not in ro.KNOWN:return out
    for i,r in enumerate(q.read_row_group(j,columns=["messages","window_index","parent_uid"]).to_pylist()):
        if r["window_index"] or r["parent_uid"]:continue
        out.append(("efe",suite,label,p+"/"+str(i),["\n".join(c["text"] for c in a.get("content") or [] if c.get("type")=="text" and c.get("text")) for a in r["messages"] if a["role"]=="assistant"]))
    return out

def collect():
    from .bank965 import texts as t5
    from .bank966 import texts as t6
    seen={r[5] for b in (t5,t6) for r in b() if r[1]=="train"};d=json.loads((c9.OUT/"program.json").read_text(encoding="utf-8"));all_=Counter();keep=Counter()
    with ThreadPoolExecutor(8) as pool:
        found=list(pool.map(program,[(d["id"],d["sha"],s["rfilename"]) for s in d["siblings"] if s["rfilename"].endswith(".jsonl.gz") and s["rfilename"].split("/")[1].split("__")[0] in ro.KNOWN]))
        print("program",len(found),flush=True);found+=[r for a in pool.map(efe,c7.plan()) for r in a];print("efe",len(found),flush=True)
    found+=list(longtail());found.sort(key=lambda r:ag.h("971/"+r[3]))
    with gzip.open(TEXT,"wt",encoding="utf-8") as g:
        for s,task,label,key,ms in found:
            all_[s,label]+=1;ts=clean(ms,seen)
            if len(ts)<8 or keep[s,label]>=120:continue
            keep[s,label]+=1;rng=np.random.default_rng(int(ag.h("971/"+key)[:8],16));a=[ts[i] for i in rng.permutation(len(ts))[:8]];b=sorted(ts,key=lambda t:-len(t))[:8]
            g.write(json.dumps([s,task,label,a,b],ensure_ascii=False)+"\n")
    print({" ".join(k):[keep[k],v] for k,v in sorted(all_.items())});return {" ".join(k):[keep[k],v] for k,v in sorted(all_.items())}

def scores(S):
    """Log probabilities per message and per joined text for the 966 and 970 systems."""
    from . import score966,score965 as s5,company969 as cn,tiers970
    from .collect963 import job
    texts=list(dict.fromkeys(t for s in S for w in (3,4) for t in s[w]+["\n\n".join(s[w][:k]) for k in (2,4,8)]));print(len(texts),"texts",flush=True)
    with Pool(6) as pool:x=np.vstack(pool.map(job,[texts[i:i+256] for i in range(0,len(texts),256)])).astype(np.float32)
    data={"m971":(None,x,texts)};out={}
    for tag,art in (("966",cn.ART),("970",cn.ART970)):
        H,E=s5.logits(data,tag);z=s5.norm(.65*E["m971"]+.35*H["m971"]);c=cn.predict(data,art)["m971"][:,:6];out[tag]=z[:,:32],c
    return {t:i for i,t in enumerate(texts)},out

def main():
    kept=collect() if "--collect" in sys.argv or not TEXT.exists() else None
    from .train962 import K,FAM
    S=[json.loads(l) for l in gzip.open(TEXT,"rt",encoding="utf-8")];at,P=scores(S);y=np.array([ro.KNOWN.index(s[2]) for s in S]);src=np.array([s[0] for s in S]);task=np.array([s[0]+"/"+s[1] for s in S])
    out=dict(sessions=kept,results={});rng=np.random.default_rng(971);orders=[rng.permutation(8) for _ in range(ORDERS)]
    norm=lambda a:a-np.logaddexp.reduce(a,-1,keepdims=True)
    def measure(z,c,m):
        """Hit rates per session for one combined score."""
        v,g=z.argmax(1),c.argmax(1);top=np.sort(norm(z),1)[:,-1];return (v==y)[m].astype(float),(g==FAM[y])[m].astype(float),top[m]
    for sysn,tag in (("966","966"),("970","970")):
        Z,C=P[tag];Z,C=norm(Z),norm(C)
        for source in ("program","longtail","efe"):
            if sysn=="970" and source!="efe":continue
            m=src==source;yy=y[m];tk=task[m];labs=sorted(set(yy));tab={}
            idx={w:np.array([[at[t] for t in s[w]] for s in S]) for w in (3,4)}
            for how in ("random","longest","joined random","joined longest"):
                w=3 if "random" in how else 4;hits={}
                for k in SIZES:
                    if "joined" in how:
                        j=idx[w][:,0] if k==1 else np.array([at["\n\n".join(s[w][:k])] for s in S]);r=[measure(Z[j],C[j],m)]
                    else:r=[measure(Z[idx[w][:,o[:k]]].mean(1),C[idx[w][:,o[:k]]].mean(1),m) for o in (orders if how=="random" else [np.arange(8)])]
                    ex,cm=(np.mean([a[i] for a in r],0) for i in (0,1));hits[k]=ex,cm
                    sure=np.mean([a[0][a[2]>=np.median(a[2])].mean() for a in r])
                    tab[f"{how} {k}"]=dict(exact=round(float(ex.mean()),4),exact_balanced=round(float(np.mean([ex[yy==l].mean() for l in labs])),4),company=round(float(cm.mean()),4),company_balanced=round(float(np.mean([cm[yy==l].mean() for l in labs])),4),exact_confident_half=round(float(sure),4))
                u=sorted(set(tk));q=np.random.default_rng(971).integers(len(u),size=(2000,len(u)));n=np.array([(tk==a).sum() for a in u])
                for i,name in ((0,"exact"),(1,"company")):
                    g=hits[8][i]-hits[1][i];a=np.array([g[tk==b].sum() for b in u]);tab[how+" gain "+name]=[round(float(g.mean()),4),*np.quantile(a[q].sum(1)/n[q].sum(1),[.025,.975]).round(4).tolist()]
                if how=="random":tab["by version"]={ro.KNOWN[l]:dict(sessions=int((yy==l).sum()),**{str(k):[round(float(hits[k][i][yy==l].mean()),3) for i in (0,1)] for k in SIZES}) for l in labs}
            v=Z[idx[3]].mean(1).argmax(1)[m];tab["called at eight"]={ro.KNOWN[l]:[[ro.KNOWN[a],int(n)] for a,n in Counter(v[yy==l].tolist()).most_common(3)] for l in labs}
            tab["constant"]=round(Counter(yy.tolist()).most_common(1)[0][1]/len(yy),4);tab["sessions"]=int(m.sum());out["results"][sysn+" "+source]=tab
            print("##",sysn,source,tab["sessions"],"constant",tab["constant"]);[print("  ",a,b) for a,b in tab.items() if a not in ("by version","called at eight","constant","sessions")]
            [print("     ",a,b,tab["called at eight"][a]) for a,b in tab["by version"].items()]
    REPORT.write_text(json.dumps(out,indent=1),encoding="utf-8",newline="\n")
if __name__=="__main__":main()
