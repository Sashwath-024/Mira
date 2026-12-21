"""Verify publisher files through a bounded stream. Keep no URLs, user text or traces."""
import csv,io,re,json,sys,subprocess,hashlib
from collections import Counter
from mira.diverse.data import ROOT,direct,ensure,h,norm,clean,save,digest,file,staging

BASE=ROOT/"data/fresh-v1"
REV="6fb3e27bba4185e8c05f9b8b3c5ca972192ad036"
SRC={
 "claude":(282846983,"069e256107e449282c0ed383415a216b64170afb393331b4c024f19f4d093e10"),
 "gemini":(112104516,"897565e2f528795cea5143d0bfb55c9e6e2bd1082bc3d5ea50c14d23d4e262ae"),
 "chatgpt":(2289475894,"162551d9dd2eec50e2b9dc18bd12e686f11edb774fceca2d8c340901da0e7217"),
 "grok":(1094604743,"fb98eb56f2104013e953707d069feca742e2f29362765ca6e3b1427c0159be2a"),
 "reddgr":(7506331,"8587bfaf34452696602e8d2c17e1c0e1d761d384dfa6e148739df3cb34497134")}
KEYS=["chatgpt","claude","gemini","grok"]
RISK=re.compile(r"@|https?://|www\.|(?:\d[ .()-]*){9}|(?:sk-|api[_ -]?key|password|secret|bearer |C:\\Users\\|/home/)|<[^<>]{1,40}>|\[[A-Z_]{3,35}\]",re.I)
def visible(t):
    return clean(t) if t and len(t)<=32768 and not RISK.search(t) else ""

def project(k,stream,c):
    csv.field_size_limit(64000000)
    seen=set()
    prompt=""
    last=""
    for r in csv.DictReader(stream):
        c["rows"]+=1
        role=r["role"]
        if role not in ("llm","user"):
            c["other"]+=1
            continue
        c[role]+=1
        url=r["url"]
        if url!=last:
            prompt=""
            last=url
        t=r["plain_text"] or ""
        if role=="user":
            prompt=h(re.sub(r"\W+"," ",norm(t)).strip()) if t.strip() else ""
            continue
        if not prompt or not url or r["platform"].lower()!=k:
            c["missing"]+=1
            continue
        if url in seen or r["detected_language_final"]!="English":
            continue
        t=visible(t)
        if not t:
            c["filtered"]+=1
            continue
        seen.add(url)
        yield [h(url),prompt,KEYS.index(k),t]

def secondary(data):
    from mira.diverse.extra import arrow
    pa,pq=arrow()
    ensure(hashlib.sha256(data).hexdigest()==SRC["reddgr"][1],"parquet")
    for a in pq.read_table(pa.BufferReader(data),columns=["conversation_id","source","conversation","language"]).to_pylist():
        if a["source"]!="chatgpt" or a["language"]!="en":
            continue
        prompt=""
        for t in a["conversation"]:
            v=t["content"] or ""
            if t["role"]=="user":
                prompt=h(re.sub(r"\W+"," ",norm(v)).strip()) if v.strip() else ""
            elif t["role"]=="assistant" and prompt and visible(v):
                yield [h(a["conversation_id"]),prompt,0,visible(v)]
                break

def fetch(k):
    n,sha=SRC[k]
    url=("reddgr/talking-to-chatbots-chats/resolve/e6871d79bbd54eb7d5b35e063a166e76dbb31803/data/train-00000-of-00001.parquet"
         if k=="reddgr" else f"anoynsharechat/sharechat/resolve/{REV}/{k}_results_final_language_filtered.csv")
    target=direct(BASE/(k+".jsonl"))
    receipt=BASE/(k+".json")
    ensure(not receipt.exists(),"already acquired")
    c=Counter()
    hasher=hashlib.sha256()
    with subprocess.Popen(["curl.exe","-q","-fsSL","--proto","=https","--max-time","1500","--max-filesize",str(n),
                           "https://huggingface.co/datasets/"+url],stdout=subprocess.PIPE) as proc:
        class Reader(io.RawIOBase):
            def readable(self): return True
            def readinto(self,buf):
                m=proc.stdout.readinto(buf)
                hasher.update(memoryview(buf)[:m])
                return m
        with io.BufferedReader(Reader(),262144) as raw,staging(target) as tmp:
            if k=="reddgr":
                data=raw.read()
                ensure(hasher.hexdigest()==sha,"digest")
                with tmp.open('w',encoding='utf8') as out:
                    for row in secondary(data):
                        out.write(json.dumps(row,ensure_ascii=False)+'\n')
                        c['eligible']+=1
            else:
                with tmp.open("w",encoding="utf8") as out:
                    for a in project(k,io.TextIOWrapper(raw,encoding="utf-8-sig",newline=""),c):
                        out.write(json.dumps(a,ensure_ascii=False)+"\n")
                        c["eligible"]+=1
            ensure(proc.wait()==0 and hasher.hexdigest()==sha,"digest")
    save(receipt,dict(source=url,sha256=digest(target),audit=c))
    print(k,c,flush=True)

if __name__=="__main__":
    direct(BASE).mkdir(exist_ok=True)
    for key in sys.argv[1:]:
        fetch(key)
