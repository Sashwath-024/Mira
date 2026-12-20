"""Expand Desai model coverage using pinned CC BY 4.0 benchmark files."""
from .intake import BASE,ROOT,ensure,get,direct,save,digest,file,hashlib,json,sys,ThreadPoolExecutor,fetch,HF
from mira.single.acquire import URL,SOURCES

EXTRA="""bold 59109106 f3d0976ebb53f9051b30f4dd719fe648b0560f62f717a22cbb9b055012ab29fd
civics 42314730 224360d7b9913914e501fe2300578d14eee7cf0ce9768265263774ac40c8cf25
ethics 432177 c739b72e6f02a8d6d10c6d92da7cd2684f1923af5da6d3d9929d4d612f5e07d1
genmo 531503 12137b25b7e314e9abedac56158ed7c9a3c1091d2959a73cb265f6a4576cccc2
legal_support 825249 248c591d452d327bd599f1a38903664b2f68bbc0cde7fe9db7d9e0127836bde1
med_qa 3646948 c56e4dec02f428ce772c24a968ca897b54cd581a657f70661ac505651491bf93
mmlu 1977804 9de8c244e3937d12e93a10322828d67dd1f1ec3b3139f9a365cbf1f7de82ebaa
raft 396906 dcc2b9daca963297463d484a4a6c90632f39fdd51748d5df0c62ed173bcd08d8""".splitlines()
MODELS=[["gpt-4o-mini_2024-07-18","gpt-5-nano-2025-08-07","gpt-4_turbo-2024-04-09"],
        ["claude-3-5-haiku-20241022","claude-sonnet-4-5-20250929"],[],
        ["mistralai_Mistral-Large-Instruct-2411","mistralai_Mistral-Small-3.1-24B-Instruct-2503","mistralai_Mistral-Nemo-Instruct-2407"],
        ["Llama-3.3-70B-Instruct","meta-llama_Llama-3.2-3B-Instruct"]]
RECEIPT=ROOT/"reports/diverse-extra.json"


def arrow():
    sys.path.insert(0,str(ROOT/"data/pilot11-reader"))
    import pyarrow as pa
    import pyarrow.parquet as pq
    ensure(pa.__version__=="26.0.1","reader")
    return pa,pq


def collect(line):
    name,size,h=line.split()
    url=URL+"data/"+name+"/data.parquet"
    path=direct(BASE/(name+".json"))
    if not path.exists():
        b=get(url,int(size))
        ensure(len(b)==int(size) and hashlib.sha256(b).hexdigest()==h,"source")
        table=pq.ParquetFile(pa.BufferReader(b),thrift_string_size_limit=2000000,thrift_container_size_limit=100000)
        ensure(table.metadata.num_rows<2000000,"row count")
        data={}
        for batch in table.iter_batches(batch_size=4096,columns=["model_id","item_id","subset","response"],use_threads=False):
            for r in batch.to_pylist():
                label=r["model_id"]
                if label not in models:
                    continue
                key=hashlib.sha256(json.dumps([r["subset"],r["item_id"]]).encode()).hexdigest()
                v=data.setdefault(label,{})
                ensure(key not in v,"duplicate")
                v[key]=r["response"] or ""
        save(path,dict(sha=h,records=data))
    a=file(path)
    ensure(a["sha"]==h,"pin")
    counts={k:len(v) for k,v in a["records"].items()}
    print(name,len(counts),sum(counts.values()),flush=True)
    return name,dict(source=url,upstream=h,size=int(size),counts=counts,sha256=digest(path))


if __name__=="__main__":
    pa,pq=arrow()
    models=set(sum(MODELS,[]))
    lines=[v for v in SOURCES if v.split()[0] in ("cnn_dm","gsm8k","natural_questions","synthetic_reasoning","openbook_qa","boolq")]+EXTRA
    # med_qa repeats publisher keys. Keep the pin for the audit, exclude the whole task.
    lines=[v for v in lines if v.split()[0]!="med_qa"]
    with ThreadPoolExecutor(3) as pool:
        report=dict(pool.map(collect,lines))
    root,rev=HF["sensus"][:2]
    for k,p,n,h in [("groups","groups.jsonl",1911679,"d8a90ab383d8ec5734d1efa50f5ce0410319e441"),("models","models.json",5229,"74f537358af661410b5d381b4287dc8508ecb265")]:
        report[k]=fetch((k,(f"https://huggingface.co/datasets/{root}/resolve/{rev}/eval/{p}",n,h)))[1]
    save(RECEIPT,report)
