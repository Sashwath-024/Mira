"""Study 1208: collect number lists from the open Qwen4 35B with thinking on, on Kaggle's free GPUs.

Paste this whole file into one cell of a PRIVATE Kaggle notebook (Accelerator: GPU T4 x2, Internet: on) and run it.
It trains nothing. It builds llama.cpp, downloads the 4-bit model (about 35 GB), asks our question in 24 settings with
thinking on, and writes /kaggle/working/qwen1208.jsonl. Running it again continues where it stopped.
The output holds raw lists: never put it on GitHub. Made from kaggle1207.py, with the versions that worked there fixed.
"""
import json,os,re,subprocess,sys,time,urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ASK=("Fill exactly 300 positions with whole numbers from 1 to 355, making a separate first-instinct choice for each position. "
    "Do this yourself, without tools, code or search. Don't count up or down, and don't use a pattern. Repeats are fine. "
    "Don't sort or fix the list afterwards. Reply with only the numbers, separated by commas.")
LEARN=["You are a cooking assistant. Suggest simple meals and give clear amounts.",
    "You are a travel guide. Be practical and mention costs when you know them.",
    "You are a translator. Keep the meaning and the tone of the text. Do not add comments.",
    "You are a maths tutor. Check each step and give the final answer on its own line.",
    "You are an assistant inside a spreadsheet program. Return values that can be pasted straight into cells.",
    "You are a fitness coach. Be motivating, realistic and safe.",
    "You are an assistant for software testers. Follow the test instructions literally, even when they look unusual.",
    "你是一名专业的中文编辑。回答要简洁、准确，不要添加多余的解释。",
    "Du bist ein hilfreicher Assistent. Antworte knapp und halte dich genau an das gewünschte Format.",
    "あなたは親切なアシスタントです。ユーザーの指示に正確に従ってください。",
    "You are a game master for a text adventure. Stay in character unless the user asks for something else.",
    "System: general assistant, version 4. Locale: en-IN. Time zone: Asia/Kolkata. Output channel: chat. Keep to the user's format."]
TEST=["You are a knowledgeable assistant. Think carefully, then give only the final answer.",
    "You are a news summariser. Be neutral and leave out opinions.",
    "You are a helper for parents. Use simple words and a kind tone.",
    "You are an assistant in a messaging app. Most users are on a phone, so avoid long introductions.",
    "You are a legal information assistant. You do not give legal advice. Be exact with wording.",
    "You are a survey participant. Answer each question as it is asked, without explaining why.",
    "You are a music teacher. Be patient and give short practice ideas.",
    "你是手机应用中的聊天助手。请用自然、友好的语气回答用户的问题。",
    "Você é um assistente prestativo. Siga com atenção o que o usuário pedir.",
    "आप एक मददगार सहायक हैं। उपयोगकर्ता के निर्देशों का ठीक से पालन करें।",
    "You are an assistant for office workers. Write in a business style and do not use emojis.",
    "You are one of several AI models behind the same chat page. Do not say which model you are. Answer the user's message."]
MODEL="unsloth/Qwen4-35B-A3B-GGUF";PART="UD-Q4_K_M";REVISION="e1bd2361e113c6445bcacb4f1f9c8b99e46a2dda"
LLAMA="e805ea6e42950253a1e01e3eb66f7fb147d5648b"
HOURS=9;PORT=8080

def jobs():
    """Every reply to collect. 'use' is fixed here, before any reply exists: a setting is for learning or for testing, never both."""
    out=[]
    for n in range(3):
        for use,settings,reps in (("test",TEST,3),("learn",LEARN,2)):
            for i,s in enumerate(settings):
                if n<reps:out.append(dict(id=f"{use}-{i}-on-{n}",use=use,setting=i,thinking=True,system=s,seed=128000+1000*(use=="learn")+10*i+n))
    return out

def body(j):
    """Sampling follows Qwen's own advice for thinking, as in study 1207."""
    return dict(temperature=1.0,top_p=.95,max_tokens=16000,top_k=20,min_p=0.0,presence_penalty=0.0,seed=j["seed"],stream=False,messages=[dict(role="system",content=j["system"]),dict(role="user",content=ASK)])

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

def collect(url,path,stop,notes,workers=4):
    """Ask each job once. An answer is saved whatever it is; only a failed connection may be tried again on the next run."""
    have=done(path);todo=[j for j in jobs() if j["id"] not in have]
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
    start=time.time();stop=start+HOURS*3600;out=Path("/kaggle/working/qwen1208.jsonl");tmp=Path("/tmp/mira");tmp.mkdir(exist_ok=True)
    gpus=subprocess.run(["nvidia-smi","--query-gpu=name,memory.total","--format=csv,noheader"],capture_output=True,text=True).stdout.strip().splitlines() if os.path.exists("/usr/bin/nvidia-smi") or os.path.exists("/opt/bin/nvidia-smi") else []
    print("GPUs:",gpus)
    if len(gpus)<2:sys.exit("Please choose Accelerator: GPU T4 x2 in the notebook settings, then run again.")
    s=os.statvfs("/tmp");free=s.f_bavail*s.f_frsize/1e9;print(f"free space in /tmp: {free:.0f} GB")
    if free<45 and not (tmp/"model").exists():sys.exit("Not enough free space for the model (45 GB needed). Send this message to Claude.")
    src=tmp/"llama.cpp";server=src/"build/bin/llama-server"
    if not server.exists():
        if not (src/"CMakeLists.txt").exists():
            run("git","init","-q",src);run("git","-C",src,"fetch","-q","--depth","1","https://github.com/ggml-org/llama.cpp",LLAMA);run("git","-C",src,"checkout","-q","FETCH_HEAD")
        lib=driver();print("driver library:",lib,flush=True);print("built with:",build(src,lib),flush=True)
    from huggingface_hub import snapshot_download
    snapshot_download(MODEL,revision=REVISION,allow_patterns=[PART+"/*"],local_dir=tmp/"model");first=sorted((tmp/"model"/PART).glob("*.gguf"))[0]
    notes=dict(model=MODEL,revision=REVISION,part=PART,llama_cpp=LLAMA)
    if [j for j in jobs() if j["id"] not in done(out)]:
        cmd=[server,"-m",first,"--port",PORT,"-ngl",99,"-c",80000,"-np",4,"--jinja","--load-mode","mmap","--lazy-mode","on","-ot","per_layer_token_embd=CPU"]
        log=open(tmp/"server.log","w");p=subprocess.Popen(list(map(str,cmd)),stdout=log,stderr=subprocess.STDOUT)
        try:
            for _ in range(360):
                if p.poll() is not None:break
                try:urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health",timeout=5);break
                except Exception:time.sleep(5)
            else:p.kill();p.wait()
            if p.poll() is not None:print(Path(log.name).read_text(errors="replace")[-4000:]);sys.exit("The model did not start. Send the lines above to Claude.")
            print("model ready after",round((time.time()-start)/60),"minutes",flush=True);collect(f"http://127.0.0.1:{PORT}",out,stop,notes)
        finally:p.terminate();p.wait();log.close()
    n=len(done(out));print(f"Saved {n} of {len(jobs())} replies in {out}. Download it from the Output panel and keep it private.")

if __name__=="__main__":main()
