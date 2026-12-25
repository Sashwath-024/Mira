"""Study 976: a second set of unused lists, for the unchanged 975 rules.

Dubias holdout archive for GPT at xhigh and max, three unmerged Dubias contributions (pull requests 37, 45 and 50:
ERNIE, WeLM and Step 5), and the Chanshui captures (MIT, commit 114d197): DeepSeek Flash from the official API with
thinking on, Grok 4.6 and Grok 4.7.

    python -m mira.ask.extra976 dubias modeltrace archives archives2 chanshui       scores 974 and 975 once
"""
import io,json,re,sys,tarfile
from collections import defaultdict
from pathlib import Path
from . import decide as old,decide975 as new,extra975 as x,test974 as t,test975 as s

GPT="holdout-gpt-astra-sol-openrouter-openai-xhigh-max-20261217.tar.zst";PULLS=(37,45,50)
FLASH="deepseek-v4.1-flash"  # what the deepseek-flash address served on 5 October 2026

def load(dubias,folder,captures,skip):
    import zstandard
    out={k:defaultdict(list) for k in ("GPT at xhigh and max","DeepSeek and Grok captures","contributed models")};skip=set(skip)
    def add(name,key,text,n):
        a=t.usable(text or "",n)
        if a and tuple(a) not in skip:skip.add(tuple(a));out[name][key].append(a)
    with open(Path(folder)/GPT,"rb") as h:tar=tarfile.open(fileobj=io.BytesIO(zstandard.ZstdDecompressor().stream_reader(h).read()))
    for m in tar:
        part=re.fullmatch(r"holdout/raw-traces/([^/]+)/(xhigh|max)/samples\.jsonl",m.name)
        if part:
            for r in map(json.loads,filter(None,tar.extractfile(m).read().decode().split("\n"))):
                if r["status"]=="accepted":add("GPT at xhigh and max",(part[1],part[2],str(r.get("group_id"))),r.get("text"),r["expected_count"])
    for n in ("deepseek-flash","grok-4.6","grok-4.7"):
        for r in json.loads((Path(captures)/f"data_ref/captures/{n}-20261005.json").read_text(encoding="utf-8"))["records"]:
            if r["usable"]:add("DeepSeek and Grok captures",(FLASH if n=="deepseek-flash" else n,"default","chanshui"),re.sub(r"<think>.*?</think>","",r["answer"],flags=re.S),r["expected_count"])
    for p in PULLS:
        for f in t.git(dubias,"diff","--name-only",f"origin/main...refs/pr/{p}").split("\n"):
            if re.search(r"/attempts/.*\.json$",f):
                r=json.loads(t.git(dubias,"show",f"refs/pr/{p}:{f}"))
                if r["status"]=="accepted":add("contributed models",(t.label(r["response_model"]),str(p),r["task"]["condition"]),r["text"],r["task"]["expected_count"])
    return out

if __name__=="__main__":
    dubias,trace,first,folder,captures=sys.argv[1:];skip=x.seen(dubias)
    for d in (x.modeltrace(trace,skip,"dev"),x.modeltrace(trace,skip,"test"),x.archives(first,skip)):skip|={tuple(a) for v in d.values() for a in v}
    sets=load(dubias,folder,captures,skip);ways={"974":s.old_answer(json.loads(old.MODEL.read_text()),json.loads(old.CUTS.read_text())),"975":s.new_answer(json.loads(new.MODEL.read_text()),json.loads(new.CUTS.read_text()))}
    out={a:{b:s.run(v,f) for b,f in ways.items()} for a,v in sets.items()};(Path(__file__).parents[2]/"reports/test976.json").write_text(json.dumps(out,indent=1)+"\n")
    for a,r in out.items():
        for k in (1,3):
            for b,v in r.items():print(a,"|",k,"|",b);[print("    ",m,c) for m,c in v[k]["models"].items()]
