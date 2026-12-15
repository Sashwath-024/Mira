"""A separate CPU diagnostic with the same Smol360 tensors before and after rounding."""
import os
import time
from pathlib import Path
from .study import repaired
from .tasks import AUX,spec,SEED
from .collect import ROOT,direct,file,save,digest,ensure
from mira.pilot2.assets import check

BRIDGE=ROOT/"data/pilot5-bridge"


def main():
    repaired()
    os.environ.update(HF_HUB_OFFLINE="1",HF_HUB_DISABLE_TELEMETRY="1",TOKENIZERS_PARALLELISM="false")
    import torch
    import transformers as hf
    torch.set_num_threads(4)
    torch.use_deterministic_algorithms(True)
    cat=file(ROOT/"catalogue/local.json")[1]
    ensure(cat["key"]=="360M","identity")
    src=direct(ROOT/"data/weights/360M")
    for k,h in cat["sha256"].items():
        check(src/k,h)
    ensure(set(cat["sha256"])=={p.name for p in src.iterdir()},"unexpected files")
    direct(BRIDGE).mkdir(exist_ok=True)
    save(BRIDGE/"lock.json",dict(weights=cat["sha256"],torch=str(torch.__version__),transformers=hf.__version__,
        implementation=digest(Path(__file__)),tasks=digest(Path(__file__).with_name("tasks.py"))))
    tok=hf.AutoTokenizer.from_pretrained(src,local_files_only=True,trust_remote_code=False,padding_side="left")
    tok.pad_token=tok.eos_token
    model=hf.AutoModelForCausalLM.from_pretrained(src,dtype=torch.float32,attn_implementation="eager",
        local_files_only=True,trust_remote_code=False,use_safetensors=True).eval()
    with torch.inference_mode():
        for version in ("fp32","rounded"):
            if version=="rounded":
                for name,module in model.named_modules():
                    if isinstance(module,torch.nn.Linear) and name!="lm_head":
                        w=module.weight
                        step=w.abs().amax(1,keepdim=True).clamp_min(1e-12)/127
                        w.copy_((w/step).round().clamp(-127,127)*step)
            for p in AUX:
                out=direct(BRIDGE/f"{version}-{p}.json")
                if out.exists():
                    continue
                rendered=[tok.apply_chat_template(spec(p,k,"base")[0],add_generation_prompt=True,tokenize=False) for k in range(8)]
                inputs=tok(rendered,add_special_tokens=False,padding=True,return_tensors="pt")
                torch.manual_seed(SEED+p)
                start=time.monotonic()
                result=model.generate(input_ids=inputs.input_ids,attention_mask=inputs.attention_mask,do_sample=True,
                    temperature=.7,top_k=0,top_p=.9,max_new_tokens=512,pad_token_id=tok.eos_token_id,
                    eos_token_id=tok.eos_token_id,repetition_penalty=1.)
                batch=[]
                for prompt,x in zip(rendered,result[:,inputs.input_ids.shape[1]:].tolist(),strict=True):
                    ended=tok.eos_token_id in x
                    if ended:
                        x=x[:x.index(tok.eos_token_id)]
                    batch.append(dict(rendered=prompt,text=tok.decode(x,skip_special_tokens=False),eos=ended,output=len(x)+int(ended)))
                save(out,dict(seed=SEED+p,seconds=time.monotonic()-start,batch=batch))
                print(version,p,sum(a["eos"] for a in batch),flush=True)


if __name__=="__main__":
    main()
