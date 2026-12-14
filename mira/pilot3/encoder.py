"""Offline mean-pooled MiniLM representations. No fine-tuning or network in embed()."""
import os
from mira.pilot2.assets import check,fetch
from mira.storage import direct,staging
from .tasks import ROOT,C

WEIGHTS=ROOT/"data/pilot3-encoder"


def verify(download=False):
    if download:
        direct(WEIGHTS).mkdir(exist_ok=True)
    for name,h in C["encoder_sha256"].items():
        path=direct(WEIGHTS/name)
        if download:
            fetch(f"https://huggingface.co/{C['encoder']}/resolve/{C['encoder_revision']}/{name}",path,h)
        check(path,h)
    if set(p.name for p in WEIGHTS.iterdir())!=set(C["encoder_sha256"]):
        raise ValueError("unexpected encoder files")


def embed(rows,cache):
    os.environ.update(HF_HUB_OFFLINE="1",HF_HUB_DISABLE_TELEMETRY="1",TOKENIZERS_PARALLELISM="false")
    import torch
    import numpy as np
    from transformers import AutoModel,AutoTokenizer
    verify()
    torch.set_num_threads(4)
    tok=AutoTokenizer.from_pretrained(WEIGHTS,local_files_only=True,trust_remote_code=False)
    model=AutoModel.from_pretrained(WEIGHTS,local_files_only=True,trust_remote_code=False,
                                    use_safetensors=True,attn_implementation="eager").eval()
    texts=[rows[k][0] for k in sorted(rows)]
    embeddings=[]
    with torch.inference_mode():
        for i in range(0,len(texts),32):
            data=tok(texts[i:i+32],padding=True,truncation=True,max_length=256,return_tensors="pt")
            output=model(**data).last_hidden_state
            mask=data["attention_mask"].unsqueeze(-1)
            vec=(output*mask).sum(1)/mask.sum(1).clamp(min=1)
            embeddings.append(torch.nn.functional.normalize(vec,dim=1))
    matrix=torch.cat(embeddings).numpy()
    with staging(cache) as temp:
        with temp.open("wb") as f:
            np.save(f,matrix,allow_pickle=False)
    return matrix


if __name__=="__main__":
    verify(download=True)
