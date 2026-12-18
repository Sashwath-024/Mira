"""Private Harmony final-channel acquisition. No analysis-channel storage."""
import hashlib,uuid,time,re,sys
from mira.pilot4.engine import OPTIONS,server
from mira.pilot5.collect import C
from .collect import ROOT,HERE,direct,lock,file,digest,save,ensure,chat,key,CAP,valid
from .assets import PATH,SRC
from .rank import RANK,slot

OSS=ROOT/"data/pilot10-oss"
PANELS=range(28,44)
DRAWS=(0,1,5)


def slots(p):
    return [int(list(slot(p)).index(i)) for i in file(RANK)["order"][:4]]


def final(raw):
    marker="<|channel|>final<|message|>"
    if raw.count(marker)!=1:
        return ""
    prefix,body=raw.split(marker)
    if prefix:
        start="<|channel|>analysis<|message|>"
        end="<|end|><|start|>assistant"
        if not (prefix.startswith(start) and prefix.endswith(end)):
            return ""
        middle=prefix[len(start):-len(end)]
        if "<|" in middle or "|>" in middle:
            return ""
    t=body.removesuffix("<|return|>").removesuffix("<|end|>")
    if "<|" in t or "|>" in t:
        return ""
    return t


def ask(call,messages,seed):
    rendered=call("apply-template",dict(messages=messages))["prompt"]
    ensure(messages[0]["content"] in rendered and "<|start|>assistant" in rendered,"template")
    cfg=dict(C["settings"],temperature=.7,n_predict=CAP,seed=seed,prompt=rendered,special=True)
    t=time.time()
    r=call("completion",cfg)
    text=final(r["content"])
    fields=("seed","n_predict","temperature","top_p","min_p","top_k","repeat_penalty","samplers")
    row=dict(chat=messages,rendered=rendered,settings={k:r["generation_settings"][k] for k in fields},text=text,
        stop=r["stop_type"],overflow=r["truncated"],input=r["tokens_evaluated"],output=r["tokens_predicted"],
        seconds=time.time()-t,started=t)
    ok=valid(row,messages,seed,.7,CAP)
    return row,ok


def path(p,r):
    return direct(OSS/f"{r}-{p}.json")


def bank():
    return {path(p,r).name:digest(path(p,r)) for p in PANELS for r in (0,1)}


def design():
    return lock([HERE/"oss.py",HERE/"assets.py",HERE/"rank.py",ROOT/"research/pilot10-protocol.md",
                 ROOT/"reports/pilot10-ranking.json",ROOT/"mira/pilot4/engine.py",ROOT/"mira/pilot8/tasks.py"])


def configure():
    for k,v in (("-np","1"),("-c","2048"),("-ngl","9")):
        OPTIONS[OPTIONS.index(k)+1]=v
    OPTIONS.extend(["-t","5","-b","256","-ub","128"])


def main(smoke):
    configure()
    direct(OSS).mkdir(exist_ok=True)
    save(OSS/"lock.json",dict(files=design(),source=SRC,options=OPTIONS))
    for r in ([-1] if smoke else DRAWS):
        if r==5:
            save(OSS/"bank.json",bank())
        if not smoke:
            ensure(file(OSS/"screen.json")["passed"],"screen failed")
        todo=[p for p in PANELS if not path(p,r).exists()]
        if not todo:
            continue
        with server(SRC,PATH) as (call,props):
            ensure(props["build_info"]=="b13171-88405c1af" and props["chat_template"],"build")
            save(OSS/"identity.json",dict(source=SRC,build=props["build_info"],template=props["chat_template"]))
            if smoke:
                ensure(not (OSS/"screen.json").exists(),"already passed")
                previous=len(list(OSS.glob("probe-*.json")))
                ensure(previous<=6,"screen budget")
                stats=[]
                for j in range(2):
                    save(OSS/f"probe-{previous+j}.json",dict(seed=104003+j))
                    messages=[dict(role="user",content=f"Return only the integer result of {32+j} plus 10.")]
                    v,ok=ask(call,messages,104003+j)
                    stats.append(dict(ok=ok,correct=v["text"].strip()==str(42+j),tokens=v["output"],
                        seconds=v["seconds"],effort=re.findall(r"Reasoning: (\w+)",v["rendered"])))
                print(stats,flush=True)
                if all(x["ok"] and x["correct"] for x in stats):
                    save(OSS/"screen.json",dict(passed=True,stats=stats))
                else:
                    save(OSS/f"failed-screen-{previous}.json",stats)
                return
            session=uuid.uuid4().hex
            for p in todo:
                rows=[ask(call,chat(p,k),key(p,k,r))[0] for k in slots(p)]
                save(path(p,r),dict(p=p,r=r,rows=rows,session=session))
                print(r,p,flush=True)


if __name__=="__main__":
    main("--screen" in sys.argv)
