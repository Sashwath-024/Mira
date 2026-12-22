"""Ledger-checked study of visible messages. Never store the messages themselves."""
import hashlib,re
from collections import Counter,defaultdict
from . import intake944 as src, evaluate944 as ev, pi945 as pi
from .intake944 import ensure,ROOT,ex,work,np,features,save,file,digest,staging,threadpool_limits,h
from .rise import arrow
SOURCE="gkaissis/mighty-models-terrible-teammates"
REV="7b9138ad9803b1bdf993297f46fa6a60042479ac"
PINS={
 "turns":(10599126,"b591cb106df71da52ddb25892273ecf663cee19b5e98287c81523d76f71ba1fd"),
 "episodes":(108812,"55917b3a8ec200c840373dd2f02d276e316ddc977ce886904268584bd50f179b"),
 "exp1_dropout":(928575,"128a4f72783befe5bc691a58044d4057ea71c0564a97e84c29f6f9f9bda6b637"),
 "exp1_dropout_attempts":(189568,"4efb9b413e57f16144fa94c817cbf569cf6c9ec1cd7321bb3011ecb19523ae98")}
PROVIDERS={"openai":"OpenAI","anthropic":"Anthropic","google":"Google AI Studio","moonshotai":"Moonshot AI",
           "qwen":"Alibaba","meta":"Meta","deepseek":"BaseTen"}
KIMI="moonshotai/kimi-k3.1-pro"
OUT={KIMI,"meta/muse-wonder","qwen/qwen4-max","deepseek/deepseek-v4.1-flash"}
ART=ex.RUN/"team949.npz"
REPORT=ROOT/"reports/team949.json"

def table(k,fields):
    n,sha=PINS[k]
    b=work.get(work.HF+"datasets/"+SOURCE+"/resolve/"+REV+"/"+k+".parquet",n)
    ensure(len(b)==n and hashlib.sha256(b).hexdigest()==sha,"pin")
    pa,pq=arrow()
    p=pq.ParquetFile(pa.BufferReader(b),thrift_string_size_limit=2000000,thrift_container_size_limit=100000)
    ensure(p.metadata.num_rows<=11000 and sum(p.metadata.row_group(i).total_byte_size
           for i in range(p.num_row_groups))<300000000,"limit")
    return p.read(columns=fields.split(),use_threads=False).to_pylist()

def label(slug,r):
    if not slug or r["returned_model"]!=slug or PROVIDERS.get(slug.split("/")[0])!=r["provider"]:return None
    if slug in OUT:return slug
    name=work.release(slug.replace("haiku-5.5","haiku-5-5"))
    return name if name in src.TARGETS else None

def clean(t,e):
    if not isinstance(t,str) or len(t)>32768:return ""
    markers=[re.escape(e[k]) for k in ("handle_a","handle_b")]
    t=re.sub(r"(?<!\w)(?:"+"|".join(markers)+r"|astra6[02]|neon4|opus55|kimi31|muse|alibaba|meta|baseten)(?!\w)","[masked]",t,flags=re.I)
    return src.matched.clean(t)

def collect():
    episodes=table("episodes","episode_id task seed model_a model_b model_a_slug model_b_slug handle_a handle_b")
    ep={r["episode_id"]:r for r in episodes}
    ensure(len(ep)==len(episodes)==702,"episodes")
    audit=Counter()
    rows=[]
    ids=set()
    keys=set()
    for r in table("turns","episode_id task seed round role model model_slug message accepted_call_id accepted_attempt returned_model provider ledger_joined"):
        e=ep[r["episode_id"]]
        role=r["role"].lower()
        field="model_"+role
        peer="model_b_slug" if role=="a" else "model_a_slug"
        key=(r["episode_id"],r["round"],role)
        call=r["accepted_call_id"]
        ensure(call and call not in ids and key not in keys,"call")
        ids.add(call)
        keys.add(key)
        m=label(r["model_slug"],r)
        if not (m and r["ledger_joined"] and r["accepted_attempt"] and e[field]==r["model"]
                and e[field+"_slug"]==r["model_slug"] and e["task"]==r["task"] and e["seed"]==r["seed"]):
            audit["turn_metadata"]+=1
            continue
        rows.append((r["task"],h(str(r["episode_id"])),m,role,str(r["seed"]),e[peer],clean(r["message"],e)))
    attempts=defaultdict(list)
    for a in table("exp1_dropout_attempts","call_id case_id episode_id condition receiver requested_slug returned_model provider ok status finish_reason"):
        if a["ok"] and a["status"]=="ok" and a["finish_reason"]=="stop":attempts[a["call_id"]].append(a)
    for r in table("exp1_dropout","call_id case_id episode_id seed condition receiver_key receiver_slug ok status returned_model provider finish_reason raw_response"):
        e=ep[r["episode_id"]]
        ensure(e["task"]=="goalpost" and e["seed"]==r["seed"],"episode")
        call=r["call_id"]
        ensure(call and call not in ids,"attempt")
        ids.add(call)
        m=label(r["receiver_slug"],r)
        if not (m and r["ok"] and r["status"]=="ok" and r["finish_reason"]=="stop" and len(attempts[call])==1):
            audit["handoff_failed"]+=1
            continue
        a=attempts[call][0]
        if a["requested_slug"]!=r["receiver_slug"] or a["receiver"]!=r["receiver_key"] or any(
                a[k]!=r[k] for k in ("episode_id","case_id","provider","returned_model","condition")):
            audit["handoff_mismatch"]+=1
            continue
        rows.append(("handoff",h(str(r["episode_id"])),m,"receiver",str(r["seed"]),"",clean(r["raw_response"],e)))
    return rows,audit

def protect():
    seen=set()
    for art,meta in ((src.BANK,src.META),(pi.ART,pi.INDEX),(ev.bench.ART,ev.bench.META)):
        ensure(digest(art)==file(meta)["sha"],"features")
        with np.load(art,allow_pickle=False) as a:seen.update(a["ids"][:,5])
    for panel in ev.panels()[:3]:
        seen.update(ex.token(r.text) for entries in panel.values() for r in entries if r.text)
    return seen

def prepare(rows,seen):
    buckets={"code_handoff":"test","triage":"cal","calendar":"train","goalpost":"train","handoff":"train"}
    kept=[]
    counts={}
    for region in ("test","cal","train"):
        added=set()
        same=set()
        c=counts[region]=Counter()
        for task,ep,m,role,seed,peer,t in rows:
            if buckets[task]!=region:continue
            c["verified/"+m]+=1
            token=ex.token(t) if t else ""
            if not t or token in seen:
                c["empty" if not t else "overlap"]+=1
                if region!="test":continue
                token,t="",""
            if token and token in added:c["shared_prefix"]+=1
            if region=="train" and (m,token) in same:
                c["dedup"]+=1
                continue
            if token:added.add(token)
            same.add((m,token))
            c["retained/"+m]+=1
            kept.append((region,task,ep,"ledger",m,token,role,seed,peer,t))
        seen.update(added)
    return kept,counts

def main():
    rows,audit=collect()
    print(len(rows),audit,flush=True)
    kept,counts=prepare(rows,protect())
    ids=np.array([r[:-1] for r in kept])
    x=features([r[-1] for r in kept])
    if not ART.exists():
        with staging(ART) as tmp:
            with tmp.open("wb") as f:np.savez_compressed(f,x=x,ids=ids)
    with np.load(ART,allow_pickle=False) as a:
        np.testing.assert_array_equal(a["x"],x)
        np.testing.assert_array_equal(a["ids"],ids)
    out=dict(source=SOURCE,revision=REV,sha=digest(ART),verified=len(rows),audit=audit,counts=counts,
        attempts_by_task={t:Counter(r[2] for r in rows if r[0]==t) for t in sorted({r[0] for r in rows})})
    print(len(ids),counts)
    if REPORT.exists():ensure(file(REPORT)==out,"replay")
    else:save(REPORT,out)

if __name__=="__main__":
    with threadpool_limits(1):work.guarded(main)
