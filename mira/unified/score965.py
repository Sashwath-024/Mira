"""Choose and test the study 965 system. Final owners are read only with --final, after the choice is committed."""
import json,sys
from collections import Counter
import numpy as np
from . import reject964 as rj,score963 as s3,train962 as t,encoder963 as en,encoder965 as e5
from .train962 import K,FAM,ROOT,target
from .score962 import fuse,retain
from .bank965 import read,texts
from .collect965 import OUT
norm=rj.norm;REPORT=ROOT/"reports/score965.json"
HASH={"963":s3.ex.RUN/"model963.npz","965":s3.ex.RUN/"model965.npz"};ENC={"963":en.CKPT,"965":e5.CKPT}

def sets(final=False):
    data=s3.sets();ids,x=read();text={r[5]:r[7] for r in texts()}
    whole=ids[:,6]!="part"
    for s in ("cal","test")+(("final",) if final else ()):
        m=whole&(ids[:,1]==s);data["trace "+s]=ids[m],x[m].astype(np.float32),[text[a] for a in ids[m,5]]
    return data

def logits(data,tag):
    """Network and encoder log probabilities, cached per set by reply tokens."""
    path=OUT/f"logits-{tag}.npz";old=dict(np.load(path)) if path.exists() else {}
    m,mean,sd=t.models(HASH[tag]);enc=None;H={};E={}
    for k,v in data.items():
        H[k]=fuse(t.predict(m,v[1],mean,sd),"network")
        if k not in old or len(old[k])!=len(v[2]):
            enc=enc or en.trained(ENC[tag]);old[k]=en.predict(v[2],enc)
        E[k]=norm(old[k].astype(float))
    np.savez(path,**old);return H,E

def owners(hit,own):
    return float(np.mean([hit[own==o].mean() for o in sorted(set(own))]))

def exact(data,Z,cals):
    out={}
    for k in cals:
        y=np.array([target(a) for a in data[k][0][:,4]]);m=y<K;h=(Z[k][:,:K].argmax(1)==y)[m]
        out[k]=owners(h,data[k][0][m,2]) if k.startswith("trace") else float(h.mean())
    return out

def rule(data,H,E,Z,sources):
    """The 964 recipe on any list of calibration sources."""
    rows=[]
    for k in sources:
        for part in ([k,"speech cal none"] if k=="speech cal" else [k]):
            i=data[part][0]
            for j in range(len(i)):
                kn=target(i[j,4])<K
                if (kn or k!="team cal") and i[j,0]!="held":rows.append((part,j,kn,k,i[j,4],i[j,2]))
    order={k:n for n,k in enumerate((*sources,"speech cal none"))};rows.sort(key=lambda a:(order[a[0]],a[1]))
    parts=list(dict.fromkeys(a[0] for a in rows));X={k:rj.summary(H[k],E[k],data[k][2]) for k in parts}
    src,rel,qu=(np.array([a[i] for a in rows]) for i in (3,4,5));kn=np.array([a[2] for a in rows])
    x=np.stack([X[a[0]][a[1]] for a in rows]);cov=x[:,-2:];base=np.array([-Z[a[0]][a[1],K] for a in rows])
    w=np.zeros(len(rows));w[kn]=rj.weights(src[kn],rel[kn]);w[~kn]=rj.weights(src[~kn],rel[~kn])
    fold=np.zeros(len(rows),int);rng=np.random.default_rng(964);short=np.array([a.split("_")[-1] for a in rel])
    for g,mask in ((qu,kn),(short,~kn)):
        u=sorted(set(g[mask]));f=dict(zip(u,rng.permutation(len(u))%5));fold[mask]=[f[a] for a in g[mask]]
    oof={"none class":base}
    for kind in ("logistic","trees"):
        o=np.zeros(len(rows))
        for f in range(5):o[fold==f]=rj.score(rj.fit(kind,x[fold!=f],kn[fold!=f],w[fold!=f]),x[fold==f])
        oof[kind]=o
    table={};lines={};bad=[s for s in sources if (~kn&(src==s)).any()]
    for kind,o in oof.items():
        for how in ("one cut","varying cut"):
            res=o
            if how=="varying cut":q=rj.line(cov[kn],o[kn],w[kn]);res=o-q.predict(cov);lines[kind]=[float(q.intercept_),*map(float,q.coef_)]
            cut=retain([res[kn&(src==s)] for s in sources]);ok=res>=cut
            table[kind+", "+how]=dict(cut=cut,known={s:float(ok[kn&(src==s)].mean()) for s in sources},outside={s:float((ok*w)[~kn&(src==s)].sum()/w[~kn&(src==s)].sum()) for s in bad})
    best=min(table,key=lambda a:np.mean(list(table[a]["outside"].values())));kind,how=best.split(", ")
    full=None if kind=="none class" else rj.fit(kind,x,kn,w)
    def accept(k):
        xx=rj.summary(H[k],E[k],data[k][2]);o=-Z[k][:,K] if full is None else rj.score(full,xx)
        if how=="varying cut":o=o-lines[kind][0]-xx[:,-2:]@np.array(lines[kind][1:])
        return o>=table[best]["cut"]
    return accept,best,table

def test(ids,z,ok):
    y=np.array([target(a) for a in ids[:,4]]);kn=y<K;g=z[:,:K].argmax(1);hit=(g==y)&kn;out={}
    if kn.any():
        out=dict(known=int(kn.sum()),correct=int(hit.sum()),family=int((FAM[g]==FAM[y])[kn].sum()),kept=int((ok&kn).sum()),kept_correct=int((ok&hit).sum()),constant=Counter(y[kn].tolist()).most_common(1)[0][1])
        if ids.shape[1]==7 and str(ids[0,1]) in ("cal","test","final"):
            own=ids[kn,2];h=hit[kn].astype(float);u=sorted(set(own));a=np.array([h[own==o].mean() for o in u]);ix=np.random.default_rng(965).integers(len(u),size=(2000,len(u)))
            out.update(owners=len(u),owner_mean=float(a.mean()),interval=np.quantile(a[ix].mean(1),[.025,.975]).round(3).tolist())
        out["by"]={t.ro.KNOWN[j]:[int(hit[y==j].sum()),int((y==j).sum())] for j in sorted(set(y[kn]))}
    for role in sorted(set(ids[~kn,0])):m=~kn&(ids[:,0]==role);out["accepted "+str(role)]=[int((ok&m).sum()),int(m.sum())]
    return out

def main():
    final="--final" in sys.argv;data=sets(final);L={tag:logits(data,tag) for tag in ("963","965")}
    mix=lambda h,e,w:{k:norm(w*L[e][1][k]+(1-w)*L[h][0][k]) for k in data}
    S={"963 mix":("963","963",.5),"hash 965":("965","965",0.),"encoder 965":("965","965",1.),**{f"965 mix {w}":("965","965",w) for w in (.35,.5,.65)}}
    cals=("speech cal","bench cal","team cal","trace cal");Z={s:mix(*a) for s,a in S.items()};cal={s:exact(data,z,cals) for s,z in Z.items()}
    for s,a in cal.items():print(s,{k:round(v,3) for k,v in a.items()},round(np.mean(list(a.values())),4))
    best=max(cal,key=lambda s:np.mean(list(cal[s].values())))
    rules={"963 mix":(("speech cal","bench cal","team cal"),"963 mix"),"chosen":(cals,best)}
    out=dict(calibration=cal,chosen=best,rules={},tests={})
    if final:assert json.loads(REPORT.read_text(encoding="utf-8"))["chosen"]==best,"choice changed since freeze"
    for tag,(src,s) in rules.items():
        h=S[s];accept,name,table=rule(data,L[h[0]][0],L[h[1]][1],Z[s],src);out["rules"][tag]=dict(system=s,rule=name,calibration=table[name])
        print(tag,s,name,json.dumps(table[name]))
        out["tests"][tag]={k:test(data[k][0],Z[s][k],accept(k)) for k in data if "cal" not in k}
        for k,v in out["tests"][tag].items():print(tag,"|",k,{a:b for a,b in v.items() if a!="by"})
    REPORT.write_text(json.dumps(out,indent=1),encoding="utf-8",newline="\n")
if __name__=="__main__":main()
