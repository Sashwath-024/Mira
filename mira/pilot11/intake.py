"""Pinned matched cohorts. Project only final replies and provenance."""
import json,hashlib,subprocess
from collections import Counter,defaultdict
from .acquire import BASE,SHA,ROOT,OUT,scan,direct,save,ensure

GROUND=["gpt-6-luna-none","gpt-6.1-terra-none","gpt-6.2-astra-minimal",
        "claude-opus-4-5-none-native","claude-opus-4-6-default-native","claude-sonnet-4-6-default-native",
        "gemini-2.5-flash-lite-paperrepro","gemini-3.1-flash-lite-preview-default","gemini-3.8-flash-minimal",
        "deepseek-v4.1-flash-1017-default","llama-3.1-70b-bedrock","gemma-3-12b-it-hf-paperrepro"]
HH="https://huggingface.co/datasets/heihei/llm-psychology-raw-data/resolve/6f54aa64d215e3ad248d2eee9e2d801a1e4efda9/"
PINS={"GPT_5.2":"10511e22cf1ec51a52d1041d9dc223f16da9de44","GPT-5.5":"4a1bdae12c11cf11fa90ff16b4d0d3f9e8a2506b",
"Claude-Opus-4.6":"157755a5dc40ea160dd9c22cc4a79d7c9132f17d","Claude-Sonnet-4.6":"e3ff97772ab70d235d6a2f35392d8c4dfa5cbb44",
"Gemini-3-Flash-Preview":"4af286a75d066aa92f3a3497555392465f437a0a","Gemini-3.1-Pro-Preview":"bdf3a93eee030f137918d9a6f77c2d11a23c37a9",
"DeepSeek-V3.2":"a019f95cacbdceb2c181193df0ce5bf61da5e875","Kimi-K2.5":"2805da4470a18b8c345195b063e0425db74ccf4a"}
LICENSE="https://creativecommons.org/licenses/by/4.0/"


def hashtext(t):
    ensure(isinstance(t,str) and t.strip(),"key")
    return hashlib.sha256(t.encode()).hexdigest()


def persist(name,records,meta):
    meta.update(license=LICENSE,changes="Retain hashed item keys, run numbers, final responses and stop status only. No training or deployment admission.")
    p=OUT/(name+".json")
    save(p,dict(records=records,metadata=meta))
    receipt=dict(meta,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
    save(ROOT/"reports"/f"pilot11-{name}-source.json",receipt)
    print(name,len(records),receipt["sha256"])


def ground():
    notes=defaultdict(set)
    records=[]
    stops=Counter()
    for r in scan(True):
        label=r["setting"]
        if r["prompt_variant"]!="paper" or label not in GROUND:
            continue
        notes[label].add(tuple(r[k] for k in ("model_id_requested","model_id_served","provider_route","reasoning_setting")))
        stops[str(r["finish_reason"])]+=1
        records.append([GROUND.index(label),hashtext(r["word"]),int(r["run"]),r["raw_response"] or "",r["finish_reason"]])
    print(stops)
    ensure(all(len(notes[k])==1 for k in GROUND),"mixed provenance")
    persist("ground",records,dict(credit="cyrusae, The Grounding Gap, Experiment 1 reproduction",source=BASE+"data/answers/train.parquet",
        upstream_sha256=SHA,labels=GROUND,stops=stops,fields=["requested","served","route","effort"],
        provenance={k:list(next(iter(notes[k]))) for k in GROUND}))


def psychology():
    records=[]
    notes={}
    for i,(label,h) in enumerate(PINS.items()):
        url=HH+"data/exp_mbti_"+label+".json"
        b=subprocess.run(["curl.exe","-q","-fsSL","--proto","=https","--max-time","120","--retry","2",
            "--max-filesize","15000000",url],check=True,stdout=subprocess.PIPE).stdout
        ensure(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==h,"source drift")
        doc=json.loads(b)
        block=doc["results_by_persona"]["Default"]
        notes[label]=dict(source=url,blob=h,sha256=hashlib.sha256(b).hexdigest(),model=doc["model_name"],
                          api=doc["api_kind"],default_no_system=doc["config"].get("default_persona_uses_no_system_prompt"))
        ensure(len(block["responses"])==221,"item count")
        for r in block["responses"]:
            token=hashtext(r["user_prompt"])
            for s in r["samples"]:
                records.append([i,token,int(s["sample_index"]),s["raw_response"] or "","error" if s["request_error"] else "ok"])
        print(label,len(records),flush=True)
    persist("psych",records,dict(credit="heihei, LLM Psychology Raw Experiment Data",labels=list(PINS),provenance=notes))


if __name__=="__main__":
    import sys
    direct(OUT).mkdir(exist_ok=True)
    {"ground":ground,"psych":psychology}[sys.argv[1]]()
