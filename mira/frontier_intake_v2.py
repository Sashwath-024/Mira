"""Bounded public sample. No classifier imports or admission path."""
from hashlib import sha256
import json
from .frontier_intake import BASE,ROOT,direct,save

HASHES=dict(low="c50b466b0609ee364c6648b9558794e09d2f4bd1e3ffd7522e79d7dbc3ce21b3",
    medium="f075f511b494617bf1697af95ff6a47b01d70de5e1ab38a2bed98a327e51e912",
    high_part00="2c723bf76c7213b9f7bba0d789b22b86da705d4d9de408b15cc5b125aedc2ed5")
URL="https://datasets-server.huggingface.co/rows?dataset=nvidia%2FNemotron-Math-v2&config=default&split={}&offset=0&length=80"


def intake():
    snapshot=direct(BASE/"nvidia-math-high-v1.json").read_bytes()
    if sha256(snapshot).hexdigest()!="3f154fd56f632e257493ce0a0c9b56d2456c7c5d3e4b214845a72f13fef81909":
        raise ValueError("previous intake changed")
    previous=json.loads(snapshot)["records"]
    records=[]
    problems={}
    for split,h in HASHES.items():
        raw=direct(BASE/(split+"-m7.json")).read_bytes()
        if sha256(raw).hexdigest()!=h:
            raise ValueError("snapshot changed")
        problems[split]=set()
        for i,item in zip(range(80),json.loads(raw)["rows"],strict=True):
            r=item["row"]
            msgs=r["messages"]
            if (i!=item["row_idx"] or item.get("truncated_cells") or r["license"]!="cc-by-4.0"
                or r["data_source"]!="aops" or r["tools"] or r["user_name"] or r["user_url"]
                or [m["role"] for m in msgs]!=["user","assistant"] or not msgs[-1]["content"].strip()):
                raise ValueError("review required")
            key=sha256(r["problem"].encode()).hexdigest()
            problems[split].add(key)
            records.append(dict(split=split,index=i,problem_digest=key,final_answer=msgs[-1]["content"]))
    meta=dict(source="https://huggingface.co/datasets/nvidia/Nemotron-Math-v2",
        credit="NVIDIA, Nemotron-Math-v2, Math GPT-OSS AOPS subset",date="2026-12-17",
        urls={s:URL.format(s) for s in HASHES},sha256=HASHES,verified_revision=None,
        reported_source="gpt-oss-120b",license="https://creativecommons.org/licenses/by/4.0/",
        changes="Keep final answer, problem hash, split and index. Remove all other fields.",
        selection="Correctness filtered, first 80 per split. No aligned effort cohort.",
        shared_all=len(set.intersection(*problems.values())),rows=len(records),
        distinct_by_split={k:len(v) for k,v in problems.items()},status="quarantined",admitted=0)
    for field in ("problem_digest","final_answer"):
        a,b=({r[field] for r in batch} for batch in (previous,records))
        meta[field]=dict(previous=len(a),sample=len(b),overlap=len(a&b),additional=len(b-a),union=len(a|b))
    save(BASE/"nvidia-math-v2.json",dict(metadata=meta,records=records))
    save(ROOT/"reports/frontier-intake-v2.json",meta)
    print(meta["problem_digest"],meta["final_answer"],meta["shared_all"])


if __name__=="__main__":
    intake()
