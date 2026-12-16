"""Isolated licensed answer intake. Never a source of supervised Pilot 6 labels."""
import json,hashlib
from mira.plan import ROOT
from mira.storage import direct
from mira.pilot5.collect import save

BASE=ROOT/"data/frontier-intake"
SAMPLE="35ff236d96d4d1a8e730993b002200244f56d835f749c6f64db94d7ff8e1c41b"
SOURCE="https://huggingface.co/datasets/nvidia/Nemotron-Math-v2/resolve/4663e4d91f5e17e37fd0e2bee867716db8f63920/data/high.part_00.jsonl"


def intake():
    raw=direct(BASE/"math6.sample").read_bytes()
    if len(raw)!=4194304 or hashlib.sha256(raw).hexdigest()!=SAMPLE:
        raise ValueError("range changed")
    records=[]
    for line_no,line in enumerate(raw.split(b"\n")[:-1],1):
        row=json.loads(line)
        msgs=row["messages"]
        if (row["license"]!="cc-by-4.0" or row["data_source"]!="aops" or row["tools"]
            or [m["role"] for m in msgs]!=["user","assistant"] or row["user_name"] or row["user_url"]
            or not isinstance(msgs[-1]["content"],str) or not msgs[-1]["content"].strip()):
            raise ValueError("review required")
        records.append(dict(line=line_no,problem_digest=hashlib.sha256(row["problem"].encode()).hexdigest(),
                            final_answer=msgs[-1]["content"]))
    meta=dict(source=SOURCE,credit="NVIDIA, Nemotron-Math-v2, Math GPT-OSS AOPS subset",
        license="https://creativecommons.org/licenses/by/4.0/",reported_source="gpt-oss-120b",
        reported_effort="high",verified_revision=None,selection="correctness filtered, first complete lines of first 4 MiB",
        changes="Retain final answer only with problem hash and line number. Remove prompt, traces and metadata.",
        status="quarantine, no fitting or evaluation",range_sha256=SAMPLE,complete=len(records),
        distinct_problems=len({r["problem_digest"] for r in records}),distinct_answers=len({r["final_answer"] for r in records}))
    save(BASE/"nvidia-math-high-v1.json",dict(metadata=meta,records=records))
    save(ROOT/"reports/frontier-intake-v1.json",meta)
    print(meta["complete"],meta["distinct_problems"],meta["distinct_answers"])


if __name__=="__main__":
    intake()
