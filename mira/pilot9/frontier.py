"""Isolated publisher evidence. No classification or deployment admission."""
import json
from collections import Counter
from hashlib import sha256
from mira.frontier_intake import BASE,ROOT,direct,save

URL="https://datasets-server.huggingface.co/rows?dataset=mahashu%2Fai-hallucination-trials&config=default&split=train"
PINS="""80a2ddfd8dd36b5e77d9fe887b88ae1449f24613f9493460102c45ea40bc0e19
ba3a83399c6b0c4dd5b10296da3db10e13c04bfd7a4928ce11ffc186e0dc9f1e
deb1ec2c7b156689f4a91a2d12ddf90e9ba105ab0c3a038f9ca0ca00f3032178
0dd12e2da89541174bc6b3e7485f01b1e909f2ef806ed8e833742f00fd225c4f
98375a6eb44cc2c920d51fdbd9c9c72ba16e2b77a74ccb7f90ebdd5e71f76adb
94fa6e966f8637671d2f82abff0c865b4c30c0d40fd97fcb596bb9be2bf24fae
d82d243fde985a0cad2ed6fb47e8d38acbd553f11f614bb80f23d282d86e020a""".split()


def main():
    records=[]
    hashes={}
    excluded=Counter()
    for start,h in zip([4240,4330,4411,4501,4591,4681,4771],PINS,strict=True):
        data=direct(BASE/f"trials9-{start}.json").read_bytes()
        if sha256(data).hexdigest()!=h:
            raise ValueError("range")
        size=81 if start==4330 else 90
        hashes[URL+f"&offset={start}&length={size}"]=h
        for i,item in zip(range(start,start+size),json.loads(data)["rows"],strict=True):
            if i!=item["row_idx"] or item["truncated_cells"]:
                raise ValueError("partial")
            r=item["row"]
            if r["phase_number"]!="Phase 15":
                excluded[r["phase_number"]+"/"+r["model"]]+=1
                continue
            if r["response_source"]!="run_log" or not r["response"].strip() or r["response"]!=r["turns"][-1]["response"]:
                raise ValueError("provenance")
            prompts=[t["prompt"] for t in r["turns"]]
            records.append(dict(index=i,label=r["model_version"],product=r["model"],
                prompt_sequence=sha256(json.dumps(prompts).encode()).hexdigest(),
                turns=len(prompts),date=r["date"],answer=r["response"]))
    counts=Counter(r["label"] for r in records)
    groups=[Counter(r["prompt_sequence"] for r in records if r["label"]==k) for k in counts]
    if len(groups)!=2 or sorted(counts.values())!=[225,225]:
        raise ValueError("cohort")
    meta=dict(credit="M. Kowalski with Claude, ChatGPT and Gemini, AI Hallucination Research, Phase 15",
        source="https://huggingface.co/datasets/mahashu/ai-hallucination-trials",license="https://creativecommons.org/licenses/by/4.0/",
        changes="Kept final answer, date, reported labels, position, turn count and hash of ordered prompts. Dropped other fields.",
        snapshots=hashes,counts=counts,excluded=excluded,shared_sequences=len(groups[0]&groups[1]),
        balanced_pairs=sum((groups[0]&groups[1]).values()),unique_answers=len({r["answer"] for r in records}),
        status="quarantine",verified_deployments=0,admitted=0)
    save(BASE/"pilot9-trials.json",dict(metadata=meta,records=records))
    save(ROOT/"reports/pilot9-frontier.json",meta)
    print(meta["shared_sequences"],meta["balanced_pairs"],meta["unique_answers"])


if __name__=="__main__":
    main()
