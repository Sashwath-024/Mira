"""Audit Lor final answers. Never join tool activity by response ID alone."""
from . import work
from .work import json,Counter,re,file,digest,save,ensure,h,ROOT,ThreadPoolExecutor
from .transfer import ex,TARGETS,panels,threadpool_limits,np
from .visible import MARKER,pi
REPORT=ROOT/"reports/linked937.json"

def provider(e):
    meta=e.get("provider_metadata_json")
    if not isinstance(meta,str):return None
    return work.release(json.loads(meta).get("providerModelId"))

def parse(data):
    counts=Counter()
    rows=[]
    ids=Counter(a.get("event_id") for a in data)
    children=Counter(a.get("parent_event_id") for a in data)
    ordered=all(a.get("position") is not None for a in data) and len({a["position"] for a in data})==len(data)
    for i,a in enumerate(data):
        e=a.get("event")
        if not isinstance(e,dict):continue
        m=e.get("message") or {}
        if m.get("role")!="MESSAGE_ROLE_ASSISTANT":continue
        name=provider(e)
        if name not in TARGETS:counts["unverified"]+=1;continue
        if i+2>=len(data):counts[name+"/incomplete"]+=1;continue
        b,c=data[i+1:i+3]
        met,end=b["event"],c["event"]
        if not (a.get("turn_id") and a["turn_id"]==b.get("turn_id")==c.get("turn_id")
                and "metrics" in met and end.get("finish",{}).get("reason")=="FINISH_REASON_STOP"
                and not any(set(r)&{"tool_call","tool_result","retry"} for r in [e,met,end])
                and "finish" not in e and "finish" not in met and "message" not in met and "message" not in end
                and e.get("model_response_id") and e["model_response_id"]==met.get("model_response_id")
                and provider(met)==name and isinstance(e.get("index"),int)
                and e["index"]+1==met.get("index") and e["index"]+2==end.get("index")):
            counts[name+"/chain"]+=1
            continue
        if not (a.get("event_id") and b.get("event_id") and b.get("parent_event_id")==a["event_id"]
                and c.get("parent_event_id")==b["event_id"]):
            counts[name+"/parent"]+=1
            continue
        if all(r.get("event_id") and ids[r["event_id"]]==1 for r in (a,b,c)) and children[a["event_id"]]==children[b["event_id"]]==1:
            tier="linked"
        elif ordered and len(ids)==1:tier="collapsed"
        else:counts[name+"/ambiguous"]+=1;continue
        s=work.visible(m.get("content"))
        t=pi.mask(s) if s and not MARKER.search(s) and not pi.BAD.search(s) else ""
        if not t:counts[name+"/filtered"]+=1;continue
        rows.append((tier,name,t))
    return counts,rows

def select():
    ensure(digest(work.SURVEY)==work.PIN,"survey")
    items=[]
    for k,v,lic,names,files in file(work.SURVEY):
        if not re.search("repro|neurips|advjudge-2512|drifting-2602|regt-2608|iaf-table5",k,re.I):continue
        for path,n,key in files:
            priority=bool(re.search(r"\blor\b|lor_|_lor",k+"/"+path,re.I) or any(m.startswith("gpt") for m in names)
                          or "lr-matters" in k or "fire-2604" in k or "treegraft" in k)
            if priority or (len(files)<=3 and re.search("session|trace|task",path,re.I)):
                items.append((not priority,k,v,lic,n,key,path))
    used=set()
    size=0
    a=[]
    for _,k,v,lic,n,key,path in sorted(items):
        if key in used or size+n>300000000:continue
        a.append([k,v,lic,n,key,path])
        used.add(key)
        size+=n
    return a

def download(item):
    return work.download(item,parse)

def main():
    items=select()
    print(len(items),sum(r[3] for r in items),flush=True)
    train,_,_,_=panels()
    seen={ex.token(r.text) for a in train.values() for r in a}
    counts=Counter()
    records=[]
    with ThreadPoolExecutor(3) as pool:
        for i,(c,rows) in enumerate(pool.map(download,items)):
            counts.update(c)
            records.extend((tier,items[i][0],items[i][4],name,t) for tier,name,t in rows)
            if i%40==0:print(i,len(records),flush=True)
    out=dict(audit=counts,manifest=[r[:5] for r in items])
    net=ex.Unified()
    for tier in ("linked","collapsed"):
        by={}
        a=[]
        for kind,k,key,m,t in records:
            if tier!=kind:continue
            tok=ex.token(t)
            if tok in seen:counts[m+"/duplicate"]+=1;continue
            seen.add(tok)
            by.setdefault(k,{}).setdefault(key,Counter())[m]+=1
            a.append((m,t))
        z=net.scores([t for m,t in a])["mean"].argmax(1) if a else []
        out[tier]=dict(by=by,labels=Counter(m for m,t in a),correct=Counter(m for (m,t),j in zip(a,z) if TARGETS[j]==m))
        print(tier,out[tier]["labels"],out[tier]["correct"])
    if REPORT.exists():ensure(file(REPORT)==out,"replay")
    else:save(REPORT,out)

if __name__=="__main__":
    with threadpool_limits(1):work.guarded(main)
