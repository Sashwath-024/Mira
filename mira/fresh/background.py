from mira.diverse.intake import ALP,get,ThreadPoolExecutor
from .intake import BASE,json,direct,ensure,staging,hashlib,digest,save

TRAIN=["Yi-34B-Chat","cohere","falcon-40b-instruct","dbrx-instruct"]
TEST=["chatglm2-6b","phi-2"]

def acquire():
    repo,rev=ALP.rsplit("/",1)
    tree=json.loads(get(f"https://api.github.com/repos/{repo}/git/trees/{rev}?recursive=1",16000000))
    ensure(not tree["truncated"] and tree["sha"]==rev,"repo")
    items={r["path"]:r for r in tree["tree"]}
    def fetch(k):
        path=f"results/{k}/model_outputs.json"
        a=items[path]
        n=a["size"]
        ensure(a["type"]=="blob" and n<=12000000,"size")
        target=direct(BASE/(k+".raw"))
        url="https://raw.githubusercontent.com/"+ALP+"/"+path
        b=target.read_bytes() if target.exists() else get(url,n)
        ensure(len(b)==n and hashlib.sha1(b"blob "+str(n).encode()+bytes(1)+b).hexdigest()==a["sha"],"blob")
        if not target.exists():
            with staging(target) as t:
                t.write_bytes(b)
        data=json.loads(b)
        print(k,len(data),set(x["generator"] for x in data))
        return k,dict(source=url,sha256=digest(target),blob=a["sha"])
    with ThreadPoolExecutor(3) as pool:
        save(BASE/"background.json",dict(pool.map(fetch,TRAIN+TEST)))

if __name__=="__main__":
    acquire()
