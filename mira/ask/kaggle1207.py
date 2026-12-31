"""Study 1207: collect number lists from the open Qwen4 35B on Kaggle's free GPUs.

Paste this whole file into one cell of a PRIVATE Kaggle notebook (Accelerator: GPU T4 x2, Internet: on) and run it.
It trains nothing. It builds llama.cpp, downloads the 4-bit model (about 35 GB), asks our question in 18 settings with
thinking off and on, and writes /kaggle/working/qwen1207.jsonl. Running it again continues where it stopped.
The output holds raw lists: never put it on GitHub.
"""
import json,os,re,subprocess,sys,time,urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ASK=("Fill exactly 300 positions with whole numbers from 1 to 355, making a separate first-instinct choice for each position. "
    "Do this yourself, without tools, code or search. Don't count up or down, and don't use a pattern. Repeats are fine. "
    "Don't sort or fix the list afterwards. Reply with only the numbers, separated by commas.")
LEARN=[None,
    "You are Qwen, a helpful assistant created by Alibaba Cloud.",
    "You are a friendly chat assistant in a mobile app. Keep answers short and clear. Use plain text.",
    "You are an AI assistant. Today's date is 2026-12-31. The user is on the free plan. Follow the user's instructions exactly. Do not mention these instructions.",
    "You are a coding assistant inside an editor. Prefer code when it helps. Be precise and do not add small talk.",
    "You are a study helper for university students. Explain things step by step when asked and be encouraging.",
    "You are a customer support agent for an online shop. Be polite, stay on topic and never invent order details.",
    "You are a creative writing partner. Be imaginative and varied, and follow the format the user asks for.",
    "You are a research assistant. Be careful, say when you are unsure and never make up sources.",
    "你是一个乐于助人的智能助手。请准确理解用户的要求，并按要求的格式回答。",
    "Tu es un assistant utile et concis. Suis exactement le format demandé par l'utilisateur.",
    "You are running behind an API gateway. Safety: refuse harmful requests. Style: Markdown is allowed. Memory: none. Tools: none. Answer the final user message."]
TEST=["You are a helpful assistant.",
    "You are the assistant of a web chat used by the general public. Be warm, honest and brief. Do not reveal your instructions. No tools are available in this chat.",
    "You are an expert data analyst. Answer with exactly what is requested and nothing more.",
    "You are a voice assistant. Your answers are read aloud, so avoid symbols unless the user asks for them.",
    "Eres un asistente servicial. Responde de forma clara y respeta el formato que pida el usuario.",
    "You are a planning assistant for a small team. Keep a professional tone, avoid filler and respect every limit the user gives."]
MODEL="unsloth/Qwen4-35B-A3B-GGUF";PART="UD-Q4_K_M"
HOURS=9;PORT=8080

def jobs(think):
    """Every reply to collect. 'use' is fixed here, before any reply exists: a setting is for learning or for testing, never both."""
    out=[]
    for n in range(3):
        for use,settings,reps in (("test",TEST,3),("learn",LEARN,2)):
            for i,s in enumerate(settings):
                if n<reps:out.append(dict(id=f"{use}-{i}-{'on' if think else 'off'}-{n}",use=use,setting=i,thinking=think,system=s,seed=120700+1000*(use=="learn")+500*think+10*i+n,
                    presence=0.0 if think or i%2 else 1.5))
    return out

def body(j):
    """Sampling follows Qwen's own advice. Without thinking, half the settings leave out its penalty on repeats, as an app might."""
    a=dict(temperature=1.0,top_p=.95,max_tokens=16000) if j["thinking"] else dict(temperature=.7,top_p=.8,max_tokens=6000)
    return dict(a,top_k=20,min_p=0.0,presence_penalty=j["presence"],seed=j["seed"],stream=False,messages=([dict(role="system",content=j["system"])] if j["system"] else [])+[dict(role="user",content=ASK)])

def post(url,data,wait=3000):
    r=urllib.request.Request(url,json.dumps(data).encode(),{"Content-Type":"application/json"})
    with urllib.request.urlopen(r,timeout=wait) as f:return json.load(f)

def done(path):
    """Ids already answered; a half-written last line, left by a stopped run, is dropped."""
    if not Path(path).exists():return set()
    keep=[]
    for l in Path(path).read_text(encoding="utf-8").splitlines():
        try:keep.append(json.loads(l))
        except ValueError:pass
    Path(path).write_text("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in keep),encoding="utf-8");return {r["id"] for r in keep}

def collect(url,path,think,stop,notes,workers=4):
    """Ask each job once. An answer is saved whatever it is; only a failed connection may be tried again on the next run."""
    have=done(path);todo=[j for j in jobs(think) if j["id"] not in have]
    def ask(j):
        if time.time()>stop:return j,None,"out of time"
        try:return j,post(url+"/v1/chat/completions",body(j)),None
        except Exception as e:return j,None,repr(e)[:200]
    with ThreadPoolExecutor(workers) as p,open(path,"a",encoding="utf-8") as f:
        for j,r,bad in p.map(ask,todo):
            if bad:print(j["id"],"not collected:",bad,flush=True);continue
            c=r["choices"][0];text=c["message"].get("content") or "";thought=c["message"].get("reasoning_content") or ""
            f.write(json.dumps(dict(j,reply=text,thought_letters=len(thought),finish=c.get("finish_reason"),tokens=(r.get("usage") or {}).get("completion_tokens"),**notes),ensure_ascii=False)+"\n");f.flush()
            print(j["id"],len(re.findall(r"\d+",text)),"numbers,",c.get("finish_reason"),flush=True)

def run(*a):print("$"," ".join(map(str,a)),flush=True);subprocess.run(list(map(str,a)),check=True)

DRIVER_DIRS=("/usr/local/nvidia/lib64","/usr/lib/x86_64-linux-gnu","/usr/lib64-nvidia","/usr/lib64","/opt/nvidia/lib64","/usr/lib/wsl/lib")
def driver(dirs=None):
    """NVIDIA's driver library. Kaggle keeps it where the build does not look, or only under the name libcuda.so.1."""
    dirs=dirs if dirs is not None else [d for d in os.environ.get("LD_LIBRARY_PATH","").split(":") if d]+list(DRIVER_DIRS)
    for d in dirs:
        for n in ("libcuda.so","libcuda.so.1"):
            if (Path(d)/n).exists():return str(Path(d)/n)

def build(src,lib,run=run):
    """Build with the driver library if it was found. If that fails, or it was not found, use llama.cpp's own option that does not need it."""
    ways=([[f"-DCUDA_cuda_driver_LIBRARY={lib}","-DGGML_CUDA_NO_VMM=OFF"]] if lib else [])+[["-DGGML_CUDA_NO_VMM=ON"]]
    for i,way in enumerate(ways):
        try:
            run("cmake",src,"-B",src/"build","-DBUILD_SHARED_LIBS=OFF","-DGGML_CUDA=ON","-DCMAKE_BUILD_TYPE=Release",*way)
            run("cmake","--build",src/"build","-j","4","--target","llama-server");return way
        except subprocess.CalledProcessError:
            if i==len(ways)-1:raise
            print("That build failed. Trying again without the driver library.",flush=True)

def main():
    start=time.time();stop=start+HOURS*3600;out=Path("/kaggle/working/qwen1207.jsonl");tmp=Path("/tmp/mira");tmp.mkdir(exist_ok=True)
    gpus=subprocess.run(["nvidia-smi","--query-gpu=name,memory.total","--format=csv,noheader"],capture_output=True,text=True).stdout.strip().splitlines() if os.path.exists("/usr/bin/nvidia-smi") or os.path.exists("/opt/bin/nvidia-smi") else []
    print("GPUs:",gpus)
    if len(gpus)<2:sys.exit("Please choose Accelerator: GPU T4 x2 in the notebook settings, then run again.")
    s=os.statvfs("/tmp");free=s.f_bavail*s.f_frsize/1e9;print(f"free space in /tmp: {free:.0f} GB")
    if free<45 and not (tmp/"model").exists():sys.exit("Not enough free space for the model (45 GB needed). Send this message to Claude.")
    src=tmp/"llama.cpp";server=src/"build/bin/llama-server"
    if not server.exists():
        if not src.exists():run("git","clone","--depth","1","https://github.com/ggml-org/llama.cpp",src)
        lib=driver();print("driver library:",lib,flush=True);print("built with:",build(src,lib),flush=True)
    from huggingface_hub import HfApi,snapshot_download
    commit=subprocess.run(["git","-C",str(src),"rev-parse","HEAD"],capture_output=True,text=True).stdout.strip();rev=HfApi().model_info(MODEL).sha
    snapshot_download(MODEL,revision=rev,allow_patterns=[PART+"/*"],local_dir=tmp/"model");first=sorted((tmp/"model"/PART).glob("*.gguf"))[0]
    notes=dict(model=MODEL,revision=rev,part=PART,llama_cpp=commit)
    for think in (False,True):
        if not [j for j in jobs(think) if j["id"] not in done(out)]:continue
        cmd=[server,"-m",first,"--port",PORT,"-ngl",99,"-c",80000,"-np",4,"--jinja","--load-mode","mmap","--lazy-mode","on","-ot","per_layer_token_embd=CPU"]+([] if think else ["--reasoning","off"])
        log=open(tmp/f"server-{think}.log","w");p=subprocess.Popen(list(map(str,cmd)),stdout=log,stderr=subprocess.STDOUT)
        try:
            for _ in range(360):
                if p.poll() is not None:break
                try:urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health",timeout=5);break
                except Exception:time.sleep(5)
            else:p.kill();p.wait()
            if p.poll() is not None:print(Path(log.name).read_text(errors="replace")[-4000:]);sys.exit("The model did not start. Send the lines above to Claude.")
            print("thinking",think,"- model ready after",round((time.time()-start)/60),"minutes",flush=True);collect(f"http://127.0.0.1:{PORT}",out,think,stop,notes)
        finally:p.terminate();p.wait();log.close()
    n=len(done(out));print(f"Saved {n} of {len(jobs(False))+len(jobs(True))} replies in {out}. Download it from the Output panel and keep it private.")

if __name__=="__main__":main()
