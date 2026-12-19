"""Post hoc stress checks. Never export a detector or a threshold."""
import re
from .evaluate import *


def run(name):
    x,c,r=data(name)
    n=9 if name=="ground" else 6
    source=file(OUT/(name+".json"))
    hidden=sum(bool(HIDDEN.search(t)) for _,_,_,t,_ in source["records"])
    ensure(not hidden,"channel contamination")
    # Audit analytic rows only. The source receipt also includes five reserved items.
    out=dict(masked_channel_rows=hidden,counts=[],sensitivity={})
    for i in range(x.shape[1]):
        a=x[:,i]
        out["counts"].append(dict(valid=int((a!="").sum()),slots=a.size,
            repeated_queries=sum(bool(v) and v in row[:2] for row in a for v in row[2:]),
            query_slots=a[:,2:].size))
    m=model()
    for variant in ("unmatched","no_equal","broad_mask"):
        y=x.copy()
        if variant=="unmatched":
            for lo,hi in ((0,c*8),(c*8,len(x))):
                y[lo:hi,:,:2]=np.roll(x[lo:hi,:,:2],8,axis=0)
        if variant=="no_equal":
            for item in y:
                bank=set(item[:n,:2].flat)
                probes=item[:,2:]
                probes[np.isin(probes,list(bank))]=""
        if variant=="broad_mask":
            regex=re.compile(r"(?i)\b(?:gpt|chatgpt|openai|claude|opus|sonnet|gemini|google|meta|llama|gemma|deepseek|kimi|moonshot|openrouter|bedrock|deepinfra|ai studio|luna|terra|astra)\w*(?:[_.-]\w+)*\b")
            y=np.vectorize(lambda t:regex.sub("[redacted]",t),otypes=[object])(x)
        z,g=vectorize(y,m,n)
        for k in (4,8):
            values=z[:,:n,:,:k,:,0].sum(3)
            perm=np.random.default_rng(SEED).random((len(values),1,values.shape[2],n)).argsort(-1)
            pos=np.take_along_axis(values,perm,axis=3).argmax(-1,keepdims=True)
            pred=np.take_along_axis(perm,pos,axis=3)[c:,...,0]
            evidence=g[c:,:n,:,:k].any(-1)
            hits=(pred==np.arange(n)[None,:,None])&evidence
            out["sensitivity"][variant+str(k)]=dict(correct=int(hits.sum()),total=hits.size,
                 with_evidence=int(evidence.sum()),per_label=hits.sum((0,2)).tolist())
    save(ROOT/"reports"/f"pilot11-{name}-sensitivity.json",out)
    print(name,[(k,v["correct"],v["with_evidence"]) for k,v in out["sensitivity"].items()])


if __name__=="__main__":
    import sys
    with threadpool_limits(limits=1):
        run(sys.argv[1])
