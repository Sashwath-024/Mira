"""Matched CPU diagnostic. Import the pinned reader only from the verified wheel."""
import os,sys,time,hashlib
from concurrent.futures import ThreadPoolExecutor
from .collect import ROOT,HERE,MODELS,check,path,direct,file,digest,ensure,save,server
from .tasks import AUX,spec,key
from mira.pilot5.collect import C

BASE=ROOT/"data/weights/360M"
OUT=ROOT/"data/pilot6-bridge"
WHEEL=ROOT/"data/pilot6-reader/gguf-0.19.0-py3-none-any.whl"
PIN="70bcd10edfe697fb2dad6e40af2234b9d8ece9a41a99761405121ebda1c3c1cd"
VERSIONS=("llama","native","rounded","dequant")


def weights(model):
    import torch
    check(WHEEL,PIN)
    check(path(0),MODELS[0]["sha256"])
    sys.path.insert(0,str(direct(WHEEL)))
    import gguf
    g=gguf.GGUFReader(str(path(0)))
    mapping={"token_embd.weight":"model.embed_tokens.weight","output_norm.weight":"model.norm.weight"}
    for layer in range(32):
        for src,dst in zip(("attn_norm","attn_k","attn_q","attn_v","attn_output","ffn_norm","ffn_down","ffn_gate","ffn_up"),
                            ("input_layernorm","self_attn.k_proj","self_attn.q_proj","self_attn.v_proj","self_attn.o_proj",
                             "post_attention_layernorm","mlp.down_proj","mlp.gate_proj","mlp.up_proj"),strict=True):
            mapping[f"blk.{layer}.{src}.weight"]=f"model.layers.{layer}.{dst}.weight"
    params=dict(model.named_parameters())
    ensure(set(mapping.values())==set(params) and len(mapping)==len(g.tensors),"tensor map")
    for t in g.tensors:
        weight=params[mapping.pop(t.name)]
        arr=gguf.dequantize(t.data,t.tensor_type).copy()
        if ".attn_q." in t.name or ".attn_k." in t.name:
            heads=15 if ".attn_q." in t.name else 5
            arr=arr.reshape(heads,32,2,960).swapaxes(1,2).reshape(arr.shape)
        ensure(tuple(weight.shape)==arr.shape,"tensor layout")
        weight.copy_(torch.from_numpy(arr))
    ensure(not mapping,"unmapped tensor")


def llama():
    with server(MODELS[0],path(0),cpu=True) as (call,props),ThreadPoolExecutor(8) as pool:
        ensure(props["build_info"]=="b13171-88405c1af","runtime")
        for p in AUX:
            dest=OUT/f"llama-{p}.json"
            if direct(dest).exists():
                continue
            def generate(k):
                chat,_=spec(p,k,"base")
                rendered=call("apply-template",dict(messages=chat))["prompt"]
                ids=call("tokenize",dict(content=rendered,add_special=True,parse_special=True))["tokens"]
                ensure(all(t["content"] in rendered for t in chat),"input")
                cfg=dict(C["settings"],temperature=0.,n_predict=512,seed=key(0,p,k),prompt=ids)
                a=call("completion",cfg)
                ensure(a["generation_settings"]["temperature"]==0 and not a["truncated"],"greedy")
                return dict(ids=ids,rendered=rendered,eos=a["stop_type"]=="eos",output=a["tokens_predicted"],text=a["content"])
            start=time.monotonic()
            batch=list(pool.map(generate,range(10)))
            save(dest,dict(batch=batch,seconds=time.monotonic()-start))
            print("llama",p,flush=True)


def main():
    os.environ.update(HF_HUB_OFFLINE="1",HF_HUB_DISABLE_TELEMETRY="1",TOKENIZERS_PARALLELISM="false")
    import torch,transformers as hf
    torch.set_num_threads(4)
    torch.use_deterministic_algorithms(True)
    cat=file(ROOT/"catalogue/local.json")[1]
    for k,h in cat["sha256"].items():
        check(BASE/k,h)
    check(WHEEL,PIN)
    direct(OUT).mkdir(exist_ok=True)
    save(OUT/"lock.json",dict(gguf=MODELS[0],source=cat,reader=PIN,version=hf.__version__,torch=str(torch.__version__),
                              implementation=digest(HERE/"bridge.py")))
    llama()
    tok=hf.AutoTokenizer.from_pretrained(BASE,local_files_only=True,trust_remote_code=False,padding_side="left")
    tok.pad_token=tok.eos_token
    model=hf.AutoModelForCausalLM.from_pretrained(BASE,dtype=torch.float32,attn_implementation="eager",
                         local_files_only=True,trust_remote_code=False,use_safetensors=True).eval()
    with torch.inference_mode():
        for version in VERSIONS[1:]:
            if version=="rounded":
                for name,module in model.named_modules():
                    if isinstance(module,torch.nn.Linear) and name!="lm_head":
                        w=module.weight
                        scale=w.abs().amax(1,keepdim=True).clamp_min(1e-12)/127
                        w.copy_((w/scale).round().clamp(-127,127)*scale)
            if version=="dequant":
                weights(model)
            for p in AUX:
                dest=OUT/f"{version}-{p}.json"
                if direct(dest).exists():
                    continue
                a=file(OUT/f"llama-{p}.json")["batch"]
                ids=[x["ids"] for x in a]
                ensure(all(tok.encode(x["rendered"],add_special_tokens=False)==x["ids"] for x in a),"tokenization mismatch")
                inputs=tok.pad({"input_ids":ids},padding=True,return_tensors="pt",return_attention_mask=True)
                start=time.monotonic()
                values=model.generate(input_ids=inputs.input_ids,attention_mask=inputs.attention_mask,do_sample=False,
                                       max_new_tokens=512,pad_token_id=2,eos_token_id=2,repetition_penalty=1.)
                batch=[]
                for seq in values[:,inputs.input_ids.shape[1]:].tolist():
                    eos=2 in seq
                    if eos:
                        seq=seq[:seq.index(2)]
                    batch.append(dict(text=tok.decode(seq,skip_special_tokens=False),output=len(seq)+int(eos),eos=eos))
                save(dest,dict(batch=batch,seconds=time.monotonic()-start))
                print(version,p,flush=True)


if __name__=="__main__":
    main()
