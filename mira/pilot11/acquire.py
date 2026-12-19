"""Private projection of pinned public records. Never deserialize Python objects."""
import subprocess,sys,hashlib,json
from collections import Counter
from mira.pilot8.collect import ROOT,direct,ensure,save

BASE="https://huggingface.co/datasets/cyrusae/grounding-gap-exp1/resolve/843f39715cd70f67e6619d7bbbff993c46fe7d4e/"
SHA="7ad326d70913c2de0048ccaa078e185aff73f5fb8fb9faaab5bba8ac355b67d4"
OUT=ROOT/"data/pilot11"
VARIANT="ftm_wl_no_frame"


def scan(full=False):
    sys.path.insert(0,str(direct(ROOT/"data/pilot11-reader")))
    import pyarrow as pa
    import pyarrow.parquet as pq
    ensure(pa.__version__=="26.0.1","reader")
    data=subprocess.run(["curl.exe","-q","-fsSL","--proto","=https","--max-filesize","49863562",
        "--max-time","240","--retry","2",BASE+"data/answers/train.parquet"],stdout=subprocess.PIPE,check=True).stdout
    ensure(len(data)==49863562 and hashlib.sha256(data).hexdigest()==SHA,"source drift")
    src=pq.ParquetFile(pa.BufferReader(data),thrift_string_size_limit=2000000,thrift_container_size_limit=100000)
    ensure(src.metadata.num_rows==486380,"count")
    columns="source setting model_id_requested model_id_served provider_route reasoning_setting prompt_variant".split()
    if full:
        columns.extend(["word","run","raw_response","finish_reason"])
    for b in src.iter_batches(batch_size=4096,columns=columns,use_threads=False):
        for r in b.to_pylist():
            if r["source"]=="ours":
                yield r


if __name__=="__main__":
    counts=Counter((row["setting"],row["prompt_variant"],row["provider_route"]) for row in scan())
    for k,v in counts.items():
        if any(x in k[0].lower() for x in ("gemini","gpt","sonnet-4","haiku-4","opus-4-5")):
            print(*k,v)
