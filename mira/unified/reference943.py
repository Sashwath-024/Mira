"""Build or query a private, offline reference bank for coding-agent replies."""
import sys
from scipy.sparse import csr_matrix
from . import verify942 as v
from .verify942 import np, ex, TARGETS, ensure, digest, file, save, json, staging, threadpool_limits

ART=ex.RUN/"reference943.npz"
META=v.ROOT/"reports/reference943.json"
REPORT=v.ROOT/"reports/transfer943.json"
METHODS=("original","similarity","cosine")

def margin(z):
    s=np.sort(z,axis=1)
    return s[:,-1]-s[:,-2]

def aggregate(mats,y,n):
    ensure(set(y)==set(range(n)),"missing label")
    return [np.column_stack([z[:,y==i].mean(1) for i in range(n)]) for z in mats]

def calibration(bank,labels,base,both):
    values=[]
    for i,r in enumerate(bank):
        use=np.array([a.group!=r.group and ex.token(a.text)!=ex.token(r.text) for a in bank])
        y=np.array([labels.index(a.model) for a in bank])[use]
        sim,cos=aggregate([z[i:i+1,use] for z in both],y,len(labels))
        values.append([margin(z)[0] for z in (base[i:i+1],sim,cos)])
    return np.quantile(values,.4,axis=0)

def pack(feat,enc):
    views,s=enc
    data=dict(style=s)
    for j,(vec,mat) in enumerate(zip(feat.views,views)):
        key=str(j)
        data["v"+key]=np.frombuffer(json.dumps(vec.get_feature_names_out().tolist()).encode(),dtype=np.uint8)
        data["idf"+key]=vec.idf_
        for k in ("data","indices","indptr","shape"):
            data[k+key]=np.asarray(getattr(mat,k))
    return data

def unpack(data):
    feat=v.Features.__new__(v.Features)
    feat.views=[]
    views=[]
    for key in "012":
        vec=ex.features("word" if key=="0" else "char")
        if key=="2":vec.set_params(preprocessor=v.shape)
        vec.set_params(vocabulary=json.loads(data["v"+key].tobytes()))
        vec.fit(["initialization"])
        vec.idf_=data["idf"+key]
        feat.views.append(vec)
        views.append(csr_matrix(tuple(data[k+key] for k in ("data","indices","indptr")),
                                shape=tuple(data["shape"+key])))
    return feat,(views,data["style"])

def build():
    test,_=v.dataset()
    bank={}
    for r in test:
        if r.source=="pi" and r.text and r.model in TARGETS:
            bank.setdefault((r.model,ex.token(r.text)),r)
    labels=sorted({m for m,t in bank})
    rows=list(bank.values())
    ensure(len(labels)==13 and len(rows)==86,"reference grid")
    train=sum(v.panels()[0].values(),[])
    meta=file(v.REPORT)
    ensure(digest(v.ART)==meta["sha"] and v.h(json.dumps(train))==meta["fit"]["sha"],"training")
    with np.load(v.ART,allow_pickle=False) as data:coef=data["coef"]
    feat=v.Features([r.text for r in train])
    ts=[r.text for r in rows]
    enc=feat.encode(ts)
    base=ex.Unified().scores(ts)["mean"][:,[TARGETS.index(m) for m in labels]]
    cuts=calibration(rows,labels,base,v.similarity(enc,enc,coef))
    data=pack(feat,enc)
    restored,ref=unpack(data)
    for a,b in zip(v.similarity(restored.encode(ts),ref,coef),v.similarity(enc,enc,coef)):
        np.testing.assert_allclose(a,b,atol=1e-6)
    data.update(coef=coef,y=np.array([labels.index(r.model) for r in rows]),
                tokens=np.array([ex.token(s) for s in ts]))
    if not ART.exists():
        with staging(ART) as tmp:
            with tmp.open("wb") as f:np.savez_compressed(f,**data)
    with np.load(ART,allow_pickle=False) as saved:
        for k,a in data.items():np.testing.assert_array_equal(saved[k],a)
    out=dict(labels=labels,counts=v.support(rows),cuts=dict(zip(METHODS,cuts.tolist())),
             sha=digest(ART),source=v.SOURCE,revision=v.REV)
    if META.exists():ensure(file(META)==out,"index")
    else:save(META,out)
    print(out["counts"],out["cuts"])

def scores(ts):
    meta=file(META)
    ensure(digest(ART)==meta["sha"],"index")
    with np.load(ART,allow_pickle=False) as data:
        ensure(not set(data["tokens"]).intersection(ex.token(t) for t in ts),"duplicate")
        feat,ref=unpack(data)
        z=v.similarity(feat.encode(ts),ref,data["coef"])
        return meta,dict(zip(METHODS[1:],aggregate(z,data["y"],len(meta["labels"]))))

def measure(rows,labels,z,cut):
    enrolled=np.array([r[2] in labels for r in rows])
    target=np.array([r[2] in TARGETS for r in rows])
    hit=np.array([labels[j]==r[2] for j,r in zip(z.argmax(1),rows)])
    keep=margin(z)>=cut
    def one(mask):
        return dict(enrolled=int(sum(mask&enrolled)),correct=int(sum(mask&hit)),
            retained=int(sum(mask&enrolled&keep)),hits=int(sum(mask&hit&keep)),
            unsupported=int(sum(mask&target&~enrolled)),unsupported_accepted=int(sum(mask&target&~enrolled&keep)),
            outside=int(sum(mask&~target)),outside_accepted=int(sum(mask&~target&keep)))
    tasks=np.array([r[0] for r in rows])
    return dict(all=one(np.ones(len(rows),bool)),tasks={k:one(tasks==k) for k in sorted(set(tasks))})

def evaluate():
    from .check940 import external_rows
    rows,_=external_rows()
    ts=[r[4] for r in rows]
    meta,z=scores(ts)
    labels=meta["labels"]
    base=ex.Unified().scores(ts)["mean"]
    z["original"]=base[:,[TARGETS.index(m) for m in labels]]
    out={k:measure(rows,labels,a,meta["cuts"][k]) for k,a in z.items()}
    out["full_forced"]=measure(rows,TARGETS,base,-np.inf)
    print({k:a["all"] for k,a in out.items()})
    if REPORT.exists():ensure(file(REPORT)==out,"replay")
    else:save(REPORT,out)

def query():
    print("Experimental coding replies only. 13 GPT and Claude versions. No Gemini. No probabilities.")
    print("Paste a reply and finish with a line containing only END.")
    lines=[]
    for line in sys.stdin:
        if line.strip()=="END":break
        lines.append(line)
        if sum(map(len,lines))>32768:break
    text=v.clean("".join(lines).strip())
    if not text:
        print("No decision. Empty, filtered or too long.")
        return
    meta,z=scores([text])
    for k in ("cosine","similarity"):
        result=meta["labels"][z[k].argmax()] if margin(z[k])[0]>=meta["cuts"][k] else "abstain"
        print(k,result)
    print("Unknown models may still receive a name. Do not use as proof.")

if __name__=="__main__":
    with threadpool_limits(1):
        v.work.guarded({"build":build,"evaluate":evaluate,"query":query}[sys.argv[1]])
