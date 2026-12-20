"""Fetch pinned, bounded text data. No service access, downloaded code or archives."""
from mira.single.data import ROOT,ensure,digest,direct,file,save
from mira.storage import staging
from concurrent.futures import ThreadPoolExecutor
import subprocess,json,hashlib,sys

BASE=ROOT/"data/diverse-v1"
MANIFEST=ROOT/"reports/diverse-sources.json"
ALP="tatsu-lab/alpaca_eval/cd543a149df89434d8a54582c0151c0b945c3d20"
THESIS="jakubjulis/thesis-llm-benchmark/7a50e527a340e1ebdc12a8ddae4928d69bd4cf81"
ALABELS=[
 ["gpt-4o-2024-05-13","gpt-4o-mini-2024-07-18","gpt-4-turbo-2024-04-09"],
 ["claude-3-5-sonnet-20240620","claude-3-opus-20240229","claude-3-sonnet-20240229"],
 ["gemini-pro"],
 ["mistral-large-2402","Mistral-7B-Instruct-v0.2","Mistral-7B-Instruct-v0.3"],
 ["Meta-Llama-3-70B-Instruct","Meta-Llama-3.1-70B-Instruct-Turbo","Meta-Llama-3.1-405B-Instruct-Turbo"],
 ["Qwen2-72B-Instruct"],["deepseek-llm-67b-chat"]]
JMODELS=["openai/gpt-4o","claude/claude-3-7-sonnet","gemini/gemini-2.0-flash","deepseek/deepseek-v3"]
HF={"memory":("polyarti/where-chatgpt-and-claude-disagree","b1cb2a93410f832b7a04269dd096a560f59c4621","data/all.jsonl",164611,"ebb613956b11da95231435c876bcab95ec0c7e2a"),
    "sensus":("Lorm-Labs/sensus-bench-2.0","c315293bdc34db643782833c3f1c1d85cc496004","eval/responses.jsonl",10454008,"bad210abb7bcbc885119d8f2abc724f38b1c8caa"),
    "neuro":("Lamir007/NeuroDivBench","94a9480b544ecb2d66ad70e9bf804df0da162fb6","data/responses.parquet",6813774,"f9e1fdcfe0cbe992b5cf1a5e37e76fd3e5e66b1528443717672d834841bfb714")}


def get(url,size):
    return subprocess.check_output(["curl.exe","-q","-fsSL","--proto","=https","--retry","2","--max-time","160","--max-filesize",str(size),url])


def manifest():
    out={}
    for k,(repo,rev,path,n,h) in HF.items():
        out[k]=[f"https://huggingface.co/datasets/{repo}/resolve/{rev}/{path}",n,h]
    for repo,paths in [(ALP,{f"a{i}-{j}":f"results/{label}/model_outputs.json" for i,ms in enumerate(ALABELS) for j,label in enumerate(ms)}),
                       (THESIS,{f"j{i}":f"2025-thesis/results/{m}.json" for i,m in enumerate(JMODELS)})]:
        name,rev=repo.rsplit("/",1)
        tree=json.loads(get(f"https://api.github.com/repos/{name}/git/trees/{rev}?recursive=1",16000000))
        ensure(tree["sha"]==rev and not tree["truncated"],"revision")
        items={a["path"]:a for a in tree["tree"]}
        for k,path in paths.items():
            item=items[path]
            ensure(item["type"]=="blob" and item["size"]<12000000,"bounds")
            out[k]=[f"https://raw.githubusercontent.com/{repo}/{path}",item["size"],item["sha"]]
    return out


def fetch(entry):
    k,(url,n,h)=entry
    path=direct(BASE/(k+".raw"))
    raw=path.read_bytes() if path.exists() else get(url,n)
    actual=hashlib.sha256(raw) if len(h)==64 else hashlib.sha1(b"blob "+str(n).encode()+bytes(1)+raw)
    ensure(len(raw)==n and actual.hexdigest()==h,"source mismatch "+k)
    if not path.exists():
        with staging(path) as tmp:
            tmp.write_bytes(raw)
    print(k,n,flush=True)
    return k,dict(source=url,size=n,upstream=h,sha256=digest(path))


def raw(k):
    path=direct(BASE/(k+".raw"))
    ensure(digest(path)==file(MANIFEST)[k]["sha256"],"drift")
    return path.read_bytes()


if __name__=="__main__":
    direct(BASE).mkdir(exist_ok=True)
    with ThreadPoolExecutor(4) as pool:
        receipt=dict(pool.map(fetch,manifest().items()))
    save(MANIFEST,receipt)
