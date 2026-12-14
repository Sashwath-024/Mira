"""Post hoc bounded replay of capped calls. Writes only aggregate counts."""
import os
import json
from collections import Counter
from mira.smoke import ROOT, PLAN, SOURCES, artifact, prompts, seed_for, utc
from mira.audit import audited
from mira.storage import atomic_text, direct


def main():
    os.environ.update(HF_HUB_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1",
                      TOKENIZERS_PARALLELISM="false", HF_HUB_DISABLE_PROGRESS_BARS="1")
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    rows = audited()
    pending = [k for k,r in rows.items() if r["error_category"] == "length"]
    if len(pending) != 25:
        raise ValueError("This follow-up requires the original capped subset")
    bodies = {p[0]:p[4] for p in prompts()}
    output = direct(ROOT / "runs/censor-v1.json")
    output.parent.mkdir(exist_ok=True)
    state = {"started":utc(),"status":"running","calls":0,"generated":0,"counts":{}}
    with output.open("x", encoding="utf8") as f:
        json.dump(state, f)
    torch.set_num_threads(PLAN["threads"])
    torch.use_deterministic_algorithms(True)
    affected = {128:set(),256:set()}
    for source in SOURCES:
        key = source["key"]
        path = artifact(source)
        tok = AutoTokenizer.from_pretrained(path, local_files_only=True, trust_remote_code=False)
        model = AutoModelForCausalLM.from_pretrained(path, local_files_only=True,
                    use_safetensors=True, trust_remote_code=False, dtype=torch.float32,
                    attn_implementation="eager").eval()
        counts = Counter()
        for k in pending:
            s,pid,rep = k
            if s != key:
                continue
            torch.manual_seed(seed_for(*k))
            messages = [{"role":"system","content":PLAN["system"]},{"role":"user","content":bodies[pid]}]
            text = tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
            ids = tok(text, add_special_tokens=False, return_tensors="pt")["input_ids"]
            with torch.inference_mode():
                result = model.generate(input_ids=ids, attention_mask=torch.ones_like(ids),
                         pad_token_id=tok.eos_token_id, **dict(PLAN["settings"],max_new_tokens=256))
            tokens = result[0,ids.shape[1]:]
            match = tok.decode(tokens[:64],skip_special_tokens=True) == rows[k]["raw_response"]
            eos = tokens[-1].item() == tok.eos_token_id
            counts["matched"] += int(match)
            for limit in affected:
                if match and eos and len(tokens)<=limit:
                    counts[f"eos_by_{limit}"] += 1
                else:
                    affected[limit].add(pid.split("-")[0])
            state["counts"][s] = dict(counts)
            state["calls"] += 1
            state["generated"] += len(tokens)
            atomic_text(output, json.dumps(state))
        del model
    state.update(status="completed", ended=utc(),
                 remaining_blocks={str(k):len(v) for k,v in affected.items()})
    atomic_text(output, json.dumps(state,indent=2))
    print(state)


if __name__ == "__main__":
    main()
