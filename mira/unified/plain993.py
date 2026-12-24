"""Remove Markdown the way copying from a chat page does, and measure what 991 loses. See research/study993.md."""
import json,re
from multiprocessing import Pool
import numpy as np
from .collect963 import job
from .train962 import K,ROOT,target
OUT=ROOT/"data/plain993";REPORT=ROOT/"reports/plain993.json"
LINE=((re.compile(r"^[ \t]*(?:>[ \t]?)+",re.M),""),(re.compile(r"^[ \t]*#{1,6}[ \t]+(.*?)[ \t]*#*[ \t]*$",re.M),r"\1"),(re.compile(r"^[ \t]*(?:[-*_][ \t]*){3,}$\n?",re.M),""),(re.compile(r"^[ \t]*\|?[ \t]*:?-{2,}:?[ \t]*(?:\|[ \t]*:?-{2,}:?[ \t]*)*\|?[ \t]*$\n?",re.M),""),(re.compile(r"^[ \t]*(?:[-*+•]|\d{1,3}[.)])[ \t]+",re.M),""))
SPAN=((re.compile(r"!?\[([^\]\n]+)\]\([^)\s]+\)"),r"\1"),(re.compile(r"(\*\*\*|\*\*|__)(?=\S)(.+?)(?<=\S)\1"),r"\2"),(re.compile(r"(?<![\w*])\*(?=[^\s*])([^*\n]+?)(?<=\S)\*(?![\w*])"),r"\1"),(re.compile(r"(?<!\w)_(?=[^\s_])([^_\n]+?)(?<=\S)_(?!\w)"),r"\1"),(re.compile(r"`([^`\n]+)`"),r"\1"))

def plain(t):
    if "```" in t:return t
    for p,s in (*LINE,*SPAN):t=p.sub(s,t)
    t="\n".join("\t".join(c.strip() for c in l.strip().strip("|").split("|")) if re.match(r"^\s*\|.*\|\s*$",l) else l for l in t.split("\n"))
    return re.sub(r"\n{3,}","\n\n",t).strip()

def features(name,ts):
    """Hashed features for plain texts, kept on disk by name and size."""
    OUT.mkdir(parents=True,exist_ok=True);p=OUT/f"{name}.npy"
    if p.exists() and len(x:=np.load(p))==len(ts):return x
    with Pool(8) as q:x=np.vstack(q.map(job,[ts[i:i+256] for i in range(0,len(ts),256)])).astype(np.float16)
    np.save(p,x);return x

def copies(d,names):
    out={}
    for k in names:
        i,_,ts=d[k];q=[plain(t) for t in ts];out["plain "+k]=(i,features(k.replace(" ","-"),q).astype(np.float32),q)
    return out

def main():
    from . import score965 as s5,score991 as s1,net991 as n1
    from .collect969 import company
    d={k:v for k,v in s1.sources().items() if k in ("SpeechMap","speech cal","bench cal")};d.update(copies(d,list(d)));E=s1.encoder(d);N=n1.predict(d);H,L=s5.logits(d,"991");out={}
    for k in d:
        i=d[k][0];y=np.array([target(a) for a in i[:,4]]);m=y<K;c=np.array([company(a) for a in i[:,4]]);z=s5.norm(.8*L[k]+.2*H[k]);net=(N[k]+E[k])[:,:6].argmax(1)
        out[k]=dict(replies=int(m.sum()),version=int((z[:,:K].argmax(1)==y)[m].sum()),company=int((net==c)[m].sum()),network_company=int((N[k][:,:6].argmax(1)==c)[m].sum()),encoder_company=int((E[k][:,:6].argmax(1)==c)[m].sum()),by={str(j):[int((m&(c==j)).sum()),int((m&(c==j)&(net==c)).sum())] for j in range(6)})
        if k.startswith("plain"):out[k]["changed"]=int(sum(a!=b for a,b in zip(d[k][2],d[k[6:]][2])))
        print(k,out[k],flush=True)
    REPORT.write_text(json.dumps(out,indent=1),encoding="utf-8",newline="\n")
if __name__=="__main__":main()
