"""Pin BGE by upstream Git blob or LFS digest. Offline CLS encoding only."""
from hashlib import sha1,sha256
import os
import subprocess
import numpy as np
from .assets import piece
from mira.storage import direct,staging
from mira.plan import ROOT
from mira.pilot2.assets import digest

BASE=ROOT/"data/pilot6-bge"
WEIGHT=dict(repo="BAAI/bge-small-en-v1.5",revision="5c38ec7c405ec4b44b94cc5a9bb96e735b38267a",
            size=133466304,sha256="3c9f31665447c8911517620762200d2245a2518d6e7208acc78cd9db317e21ad",file="model.safetensors")
FILES={"config.json":"3992bf890728a92476c700e6e657fd696eb94160",
       "special_tokens_map.json":"a8b3208c2884c4efb86e49300fdd3dc877220cdf",
       "tokenizer.json":"688882a79f44442ddc1f60d70334a7ff5df0fb47",
       "tokenizer_config.json":"37fca74771bc76a8e01178ce3a6055a0995f8093",
       "vocab.txt":"fb140275c155a9c7c5a3b3e0e77a9e839594a938","model.safetensors":WEIGHT["sha256"]}


def verify(download=False):
    direct(BASE).mkdir(exist_ok=True)
    for name,h in FILES.items():
        path=direct(BASE/name)
        def check(f):
            if len(h)==64:
                value=digest(f)
            else:
                data=f.read_bytes()
                value=sha1(f"blob {len(data)}\\0".encode().replace(b"\\0",bytes(1))+data).hexdigest()
            if value!=h:
                raise ValueError(name)
        if download and not path.exists():
            with staging(path) as tmp:
                if len(h)==64:
                    from .assets import BLOCK,STORE
                    direct(STORE).mkdir(exist_ok=True)
                    with tmp.open("wb") as out:
                        for i in range(0,WEIGHT["size"],BLOCK):
                            out.write(piece((WEIGHT,i)).read_bytes())
                else:
                    subprocess.run(["curl.exe","-q","--fail","--silent","--show-error","--location","--proto","=https",
                        "--retry","3","--max-time","180","-o",str(tmp),
                        "https://huggingface.co/{repo}/resolve/{revision}/".format(**WEIGHT)+name],check=True)
                check(tmp)
        check(path)
    if set(FILES)!=set(p.name for p in BASE.iterdir()):
        raise ValueError("encoder files")


def encode(texts):
    os.environ.update(HF_HUB_OFFLINE="1",HF_HUB_DISABLE_TELEMETRY="1",TOKENIZERS_PARALLELISM="false")
    import torch
    from transformers import AutoModel,AutoTokenizer
    verify()
    torch.set_num_threads(4)
    tok=AutoTokenizer.from_pretrained(BASE,local_files_only=True,trust_remote_code=False)
    model=AutoModel.from_pretrained(BASE,local_files_only=True,trust_remote_code=False,use_safetensors=True,
                                    attn_implementation="eager").eval()
    order=sorted(range(len(texts)),key=lambda i:len(texts[i]))
    result=np.empty((len(texts),384),np.float32)
    with torch.inference_mode():
        for i in range(0,len(order),32):
            ids=order[i:i+32]
            tokens=tok([texts[j] for j in ids],padding=True,truncation=True,max_length=512,return_tensors="pt")
            result[ids]=torch.nn.functional.normalize(model(**tokens).last_hidden_state[:,0],dim=-1).numpy()
    return result


if __name__=="__main__":
    verify(True)
    print("BGE verified")
