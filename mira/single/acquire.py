"""Read bounded public Parquet files. Keep only paired final texts locally."""
import sys,hashlib,subprocess,json
from concurrent.futures import ThreadPoolExecutor
from mira.pilot8.collect import ROOT,ensure,save,direct,file,digest
URL="https://huggingface.co/datasets/madesai/what-ai-benchmarks-actually-measure/resolve/312b2fc765628cadbdc6117afee77f76803f2ba1/"
BASE=ROOT/"data/single-v1"
SOURCES="""cnn_dm 36092102 93662e122d3373c7c6a18ba02ec8eafcb4d6a95948e5039322cf781c030d27e1
gsm8k 10876315 b604795718688451bbd4acea37c636d4caee4c71fe3f8466fa3440e9b553afd7
narrative_qa 918987 e2f2b657fb5ced08ba90561a0b641ba483f165a0a0de1a690ccf06fa11fbb726
natural_questions 3789029 a2e3932c984815c5025ae10ad528fab8d60b75f2909b21599e8c8e9acb14685a
openbook_qa 1689252 b6966108c249fa7b014b770a2228ce53e57512f1b873a86e885ec7a9a611b631
synthetic_reasoning 666655 f4c7d49ac167d332ceb5c183ef3a6504072401602d47c500991d253ac9ff843a
wiki_fact 2466777 90322ebb4c10fb373f7ab42aa01e8d34e700d3c09c3c50d6658b9a992b2f7925
xsum 17557235 bf629753a86bf92ff81a0246227932ac9b584da8999e8f218320716d8c11e8d1
math 143927 5f204b383a44ff7207a7803a2ee65da7aaecff2ee253dd3ced3e33b06e72b52b
boolq 504763 7c155c4cca2ca00b2eadc54b926afff8f19fd521ca7fac342f3d19f7cfa10a04""".splitlines()


def get(line):
    name,size,h=line.split()
    p=direct(BASE/(name+".json"))
    if not p.exists():
        raw=subprocess.run(["curl.exe","-q","-fsSL","--proto","=https","--max-filesize",size,"--retry","3",
            "--max-time","180",URL+"data/"+name+"/data.parquet"],check=True,stdout=subprocess.PIPE).stdout
        ensure(len(raw)==int(size) and hashlib.sha256(raw).hexdigest()==h,"source drift")
        table=pq.ParquetFile(pa.BufferReader(raw),thrift_string_size_limit=2000000,thrift_container_size_limit=100000)
        ensure(table.metadata.num_rows<=2000000,"bounds")
        records={}
        for batch in table.iter_batches(batch_size=2048,columns=["model_id","item_id","subset","response"],use_threads=False):
            for row in batch.to_pylist():
                m=row["model_id"]
                if any(t in m.lower() for t in ("claude","gpt-5","gpt-4o","grok","qwen3-30")):
                    key=hashlib.sha256(json.dumps([row["subset"],row["item_id"]]).encode()).hexdigest()
                    group=records.setdefault(m,{})
                    ensure(key not in group,"duplicate task")
                    group[key]=row["response"] or ""
        save(p,dict(records=records,source=h))
    v=file(p)
    ensure(v["source"]==h,"manifest")
    print(name,{m:len(t) for m,t in v["records"].items()},flush=True)


if __name__=="__main__":
    sys.path.insert(0,str(direct(ROOT/"data/pilot11-reader")))
    import pyarrow as pa
    import pyarrow.parquet as pq
    ensure(pa.__version__=="26.0.1","version")
    direct(BASE).mkdir(exist_ok=True)
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(get,SOURCES))
