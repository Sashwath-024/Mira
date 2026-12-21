"""One masked answer per attempt. All benchmark-only sources stay outside training."""
from collections import Counter,defaultdict
from typing import NamedTuple
import re
from .acquire import ROOT,SOURCES,BASE,items,json,digest,file,save,ensure
from mira.single.data import norm,clean

FOUR=("gpt-6.3-astra","claude-opus-5-5","claude-fable-5-2","gemini-4-neon")
SIX=("gpt-6-luna","gpt-6.1-sol","claude-opus-5-5","claude-sonnet-5-5","claude-haiku-5-5","gemini-4-argon")
AUDIT=ROOT/"reports/current-input.json"
class Row(NamedTuple):
    source:str
    group:str
    setting:str
    model:str
    text:str
    @property
    def y(self):
        return family(self.model)

def family(m):
    return next((i for i,v in enumerate(("gpt-","claude-","gemini-")) if m.startswith(v)),3)

def mask(t):
    if not t or len(t)>32768:
        return ""
    t=re.sub(r"\b(?:astra|sol|terra|luna|neon|argon|hydrogen|carbon|fable|opus|sonnet|haiku|chatgpt|gpt|gemini|claude|mistral|grok|qwen|deepseek|gemma|llama|kimi|moonshot|smollm|granite|nemotron|phi|ministral|glm|falcon|cohere|dbrx)(?:[-_. ]?\d+[a-z]?)*\b","[masked]",t,flags=re.I)
    return clean(t)

def data():
    for f,p in items("choice"):
        for r in map(json.loads,p.read_bytes().splitlines()):
            m=r["model_key"].replace("fable-5.2","fable-5-2")
            split=r.get("prong","prong4")[:6]
            if split!="prong4":
                ensure(r["resolved_model"].split("/")[-1].replace("fable-5.2","fable-5-2")==m,"resolution")
            yield Row(split,str(r["item_id"]),m,m,mask(r["text"]) if r["ok"] else "")
    for f,p in items("writing"):
        r=file(p)
        m=r["reportedModel"]
        yield Row("write" if "v1-final" in f else "dec",r["task"],str(r["run"]),m,mask(r["text"]))
    for f,p in items("science"):
        for r in map(json.loads,p.read_bytes().splitlines()):
            m,e=r["model"].rsplit("-",1)
            ensure("singularity-gate" in r["canary"],"notice")
            yield Row("science",str(r["task_id"]),e,m,mask(r.get("response")) if r["answered"] else "")
    for f,p in items("forms"):
        a=f.split("/")
        yield Row("forms",a[3],"high",a[5],mask(p.read_text(encoding="utf8")))
    for f,p in items("essay"):
        for r in map(json.loads,p.read_bytes().splitlines()):
            ensure(r["model_served"]==r["model"],"label")
            yield Row("essay",str(r["question_id"]),str(r["run_index"]),r["model"],mask(r["text"]) if r["call_ok"] else "")

def split(a,b):
    keys={norm(r.text) for r in b if len(norm(r.text))>=20}
    bad={(r.source,r.group) for r in a if norm(r.text) in keys or not r.text}
    return [r for r in a if (r.source,r.group) not in bad]

def describe(rows):
    info={}
    for name in sorted(set(r.source for r in rows)):
        a=[r for r in rows if r.source==name]
        mat=defaultdict(Counter)
        text=defaultdict(set)
        for r in a:
            mat[r.group][r.model,r.setting]+=1
            if r.text:
                text[norm(r.text)].add(r.model)
        if name.startswith("prong"):
            ensure(all(set(m)=={(k,k) for k in FOUR} for m in mat.values()),"four")
        cells=set().union(*mat.values())
        ensure(all(max(m.values())==1 for m in mat.values()),"duplicate")
        info[name]=dict(groups=len(mat),attempts=len(a),empty=sum(not r.text for r in a),
            missing=sum(len(cells-set(m)) for m in mat.values()),distinct=len(text),
            shared=sum(len(ms)>1 for ms in text.values()),counts=Counter(r.model for r in a),
            valid=Counter(r.model for r in a if r.text),settings=Counter(r.setting for r in a))
    return dict(studies=info,pins=SOURCES,receipts={k:digest(BASE/(k+".json")) for k in SOURCES})
def checked():
    rows=list(data())
    audit=describe(rows)
    if AUDIT.exists():
        ensure(audit==file(AUDIT),"audit")
    else:
        save(AUDIT,audit)
    return rows

if __name__=="__main__":
    checked()
    for k,d in file(AUDIT)["studies"].items():
        print(k,{j:v for j,v in d.items() if isinstance(v,int)})
