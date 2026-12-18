"""Verified text-only direct-answer mode."""
import time,uuid,sys,re
from .oss import (PANELS,DRAWS,slots,OPTIONS,server,ROOT,HERE,direct,file,save,digest,lock,key,chat,valid,
                  CAP,ensure,C)
from .qwen_asset import SRC,PATH

DEST=ROOT/"data/pilot10-direct"


def path(p,r):
    return direct(DEST/f"{r}-{p}.json")


def design():
    return lock([HERE/"qwen.py",HERE/"qwen_asset.py",HERE/"oss.py",ROOT/"research/pilot10-qwen.md",
                 ROOT/"reports/pilot10-ranking.json",ROOT/"mira/pilot8/tasks.py",ROOT/"mira/pilot4/engine.py"])


def bank():
    return {path(p,r).name:digest(path(p,r)) for p in PANELS for r in (0,1)}


def ask(call,messages,seed):
    rendered=call("apply-template",dict(messages=messages,chat_template_kwargs={"enable_thinking":False}))["prompt"]
    ensure(messages[0]["content"] in rendered and re.search(r"<think>\s*</think>\s*$",rendered),"direct template")
    cfg=dict(C["settings"],temperature=.7,n_predict=CAP,seed=seed,prompt=rendered,special=True)
    started=time.time()
    r=call("completion",cfg)
    text=r["content"].removesuffix("<|im_end|>")
    if re.search(r"<\||\|>|</?think>",text,re.I):
        text=""
    fields=("seed","n_predict","temperature","top_p","min_p","top_k","repeat_penalty","samplers")
    v=dict(chat=messages,rendered=rendered,settings={k:r["generation_settings"][k] for k in fields},text=text,
        stop=r["stop_type"],overflow=r["truncated"],input=r["tokens_evaluated"],output=r["tokens_predicted"],
        seconds=time.time()-started,started=started)
    return v,valid(v,messages,seed,.7,CAP)


def main(smoke):
    for k,v in (("-np","1"),("-c","2048")):
        OPTIONS[OPTIONS.index(k)+1]=v
    OPTIONS.extend(["--chat-template-kwargs",'{"enable_thinking":false}'])
    direct(DEST).mkdir(exist_ok=True)
    save(DEST/"lock.json",dict(files=design(),source=SRC,options=OPTIONS))
    for r in ([-1] if smoke else DRAWS):
        if r==5:
            save(DEST/"bank.json",bank())
        if not smoke:
            ensure(file(DEST/"screen.json")["passed"],"screen")
        todo=[p for p in PANELS if not path(p,r).exists()]
        if not todo:
            continue
        with server(SRC,PATH) as (call,props):
            ensure(props["build_info"]=="b13171-88405c1af" and props["chat_template"],"build")
            save(DEST/"identity.json",dict(source=SRC,build=props["build_info"],template=props["chat_template"]))
            if smoke:
                previous=len(list(DEST.glob("probe-*.json")))
                ensure(previous<=6 and not (DEST/"screen.json").exists(),"budget")
                stats=[]
                for j in range(2):
                    save(DEST/f"probe-{previous+j}.json",dict(seed=104103+j))
                    v,ok=ask(call,[dict(role="user",content=f"Return only the integer result of {32+j} plus 10.")],104103+j)
                    stats.append(dict(ok=ok,correct=v["text"].strip()==str(42+j),tokens=v["output"]))
                passed=all(x["ok"] and x["correct"] for x in stats)
                save(DEST/("screen.json" if passed else f"failed-screen-{previous}.json"),dict(passed=passed,stats=stats))
                print(stats)
                return
            session=uuid.uuid4().hex
            for p in todo:
                rows=[ask(call,chat(p,k),key(p,k,r))[0] for k in slots(p)]
                save(path(p,r),dict(p=p,r=r,rows=rows,session=session))
                print(r,p,flush=True)


if __name__=="__main__":
    main("--screen" in sys.argv)
