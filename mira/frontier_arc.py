"""Separate public benchmark intake. Match exact problem bytes, never row order."""
from hashlib import sha256
import json
from .frontier_intake import BASE,ROOT,direct,save

SOURCE="https://huggingface.co/datasets/Open-Style/Open-LLM-Benchmark"
REV="ac7c1d22c6e8c2f07f8beef09b360c8328274f9f"
HASHES={"Claude":"6ad92a4d8e9926a2675b863f6f00fef22f929096a5f5c98881b9d6e45c208389",
        "GPT3.5":"6facff6a8bf53200c603c8410f60c49370b44cd787788b732f7d849305e25f79",
        "GPT4":"5706e0190911e2974e00bf47c4c8e0911fd0fd6e88cb86767cd5f5a8d8719878",
        "GPT4o":"87ae4397a79a7f902103b0367eafbafc7c4ee517931df1b592bf62d48b24974d"}


def intake():
    groups={}
    records=[]
    for label,h in HASHES.items():
        raw=direct(BASE/f"arc-{label}.sample").read_bytes()
        if len(raw)!=131072 or sha256(raw).hexdigest()!=h:
            raise ValueError("range drift")
        # A range may end mid-codepoint. Decode complete leading characters only.
        import codecs
        text=codecs.getincrementaldecoder("utf8")().decode(raw,final=False)
        groups[label]=set()
        for i in range(80):
            if text[0]!=("," if i else "["):
                raise ValueError("array")
            text=text[1:].lstrip()
            r,j=json.JSONDecoder().raw_decode(text)
            text=text[j:].lstrip()
            if r["dataset"]!="ARC" or not r["question"].strip() or not r["os_answer"].strip():
                raise ValueError("record")
            key=sha256(r["question"].encode()).hexdigest()
            if key in groups[label]:
                raise ValueError("ambiguity")
            groups[label].add(key)
            records.append(dict(reported=label,index=i,problem_digest=key,final_answer=r["os_answer"]))
    shared=set.intersection(*groups.values())
    meta=dict(credit="Open-Style, Open-LLM-Benchmark, ARC subset",source=SOURCE,date="2026-12-17",
        urls={k:f"{SOURCE}/resolve/{REV}/Large/{k}/ARC.json" for k in HASHES},bytes_per_range=131072,
        sha256=HASHES,license="https://creativecommons.org/licenses/by/4.0/",
        changes="Keep first 80 open answers per file, exact question hash, source label and zero-based position. Drop grades, MCQ fields and questions.",
        rows=len(records),matched_questions=len(shared),matched_answers=4*len(shared),
        unique_answers=len({r["final_answer"] for r in records}),status="private provenance quarantine",
        verified_snapshots=0,admitted=0)
    save(BASE/"arc-m7.json",dict(metadata=meta,records=records))
    save(ROOT/"reports/frontier-arc.json",meta)
    print(len(records),len(shared),meta["unique_answers"])


if __name__=="__main__":
    intake()
