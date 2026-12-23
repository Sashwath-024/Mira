"""Filter for the 966 classifier. The hardest source informs the fit but not the cut. See research/study967.md."""
import json,sys
import numpy as np
from . import score966 as s6,score965 as s5,reject964 as rj,bank962
from .train962 import K,ROOT,target
from .score962 import retain
REPORT=ROOT/"reports/reject967.json";CUT=s6.CALS[:4]

def main():
    confirm="--confirm" in sys.argv;data=s6.sets(True)
    if confirm:
        ids,keep,x=bank962.read("confirm2");ix=np.flatnonzero(keep&(ids[:,3]=="whole"));text={}
        for p in bank962.OUT.glob("confirm2_*.jsonl.gz"):text.update({r[2]:r[3] for r in bank962.load(p)})
        data["confirm2"]=ids[ix],np.asarray(x[ix],np.float32),[text[a] for a in ids[ix,5]]
    L={t:s5.logits(data,t) for t in ("965","966")};mix={t:{k:s5.norm(.65*L[t][1][k]+.35*L[t][0][k]) for k in data} for t in L};Z=mix["966"]
    one={t:{k:rj.summary(L[t][0][k],L[t][1][k],data[k][2]) for k in data} for t in L}
    X={"966":one["966"],"965":one["965"],"both":{k:np.c_[one["966"][k][:,:-2],one["965"][k]] for k in data}}
    rows=[]
    for k in s6.CALS:
        for part in ([k,"speech cal none"] if k=="speech cal" else [k]):
            i=data[part][0]
            for j in range(len(i)):
                kn=target(i[j,4])<K
                if (kn or k!="team cal") and i[j,0]!="held":rows.append((part,j,kn,k,i[j,4],i[j,2]))
    src,rel,qu=(np.array([a[i] for a in rows]) for i in (3,4,5));kn=np.array([a[2] for a in rows]);w=np.zeros(len(rows))
    w[kn]=rj.weights(src[kn],rel[kn]);w[~kn]=rj.weights(src[~kn],rel[~kn]);fold=np.zeros(len(rows),int);rng=np.random.default_rng(967);short=np.array([a.split("_")[-1] for a in rel])
    for g,mask in ((qu,kn),(short,~kn)):
        u=sorted(set(g[mask]));f=dict(zip(u,rng.permutation(len(u))%5));fold[mask]=[f[a] for a in g[mask]]
    table={};full={}
    for name,xx in X.items():
        x=np.stack([xx[a[0]][a[1]] for a in rows])
        for kind in ("logistic","trees"):
            o=np.zeros(len(rows))
            for f in range(5):o[fold==f]=rj.score(rj.fit(kind,x[fold!=f],kn[fold!=f],w[fold!=f]),x[fold==f])
            cut=retain([o[kn&(src==s)] for s in CUT]);ok=o>=cut;tag=name+", "+kind;full[tag]=rj.fit(kind,x,kn,w)
            table[tag]=dict(cut=cut,known={s:float(ok[kn&(src==s)].mean()) for s in s6.CALS},outside={s:float((ok*w)[~kn&(src==s)].sum()/w[~kn&(src==s)].sum()) for s in s6.CALS if (~kn&(src==s)).any()})
            print(tag,round(np.mean(list(table[tag]["outside"].values())),4),json.dumps({a:{b:round(c,3) for b,c in table[tag][a].items()} for a in ("known","outside")}))
    best=min(table,key=lambda t:np.mean(list(table[t]["outside"].values())));print("chosen",best)
    if confirm:assert json.loads(REPORT.read_text(encoding="utf-8"))["chosen"]==best,"rule changed since freeze"
    accept={"chosen":lambda k:rj.score(full[best],X[best.split(", ")[0]][k])>=table[best]["cut"]}
    if confirm:
        accept["966 rule"]=s5.rule(data,*L["966"],Z,s6.CALS)[0];accept["965 rule"]=s5.rule(data,*L["965"],mix["965"],s6.CALS[:4])[0]
    out=dict(calibration=table,chosen=best,tests={},confirm={})
    for k in data:
        if "cal" in k or k=="confirm2":continue
        v=s5.test(data[k][0],Z[k],accept["chosen"](k));v.pop("by",None);out["tests"][k]=v;print("test |",k,{a:b for a,b in v.items() if a in ("known","correct","kept","kept_correct") or a.startswith("accepted")})
    if confirm:
        m=data["confirm2"][0][:,4]
        for n,f in accept.items():
            ok=f("confirm2");out["confirm"][n]=dict(accepted=[int(ok.sum()),len(ok)],by={str(a):[int(ok[m==a].sum()),int((m==a).sum())] for a in sorted(set(m))});print("CONFIRM2",n,out["confirm"][n])
    REPORT.write_text(json.dumps(out,indent=1),encoding="utf-8",newline="\n")
def rule(data):
    """The frozen 967 rule: boosted trees on both summaries, refitted from the same rows and seed."""
    L={t:s5.logits(data,t) for t in ("965","966")};one={t:{k:rj.summary(L[t][0][k],L[t][1][k],data[k][2]) for k in data} for t in L};X={k:np.c_[one["966"][k][:,:-2],one["965"][k]] for k in data}
    rows=[]
    for k in s6.CALS:
        for part in ([k,"speech cal none"] if k=="speech cal" else [k]):
            i=data[part][0];rows+=[(part,j,target(i[j,4])<K,k,i[j,4]) for j in range(len(i)) if (target(i[j,4])<K or k!="team cal") and i[j,0]!="held"]
    src,rel=(np.array([a[i] for a in rows]) for i in (3,4));kn=np.array([a[2] for a in rows]);w=np.zeros(len(rows))
    for m in (kn,~kn):w[m]=rj.weights(src[m],rel[m])
    was=json.loads(REPORT.read_text(encoding="utf-8"));assert was["chosen"]=="both, trees"
    d=rj.fit("trees",np.stack([X[a[0]][a[1]] for a in rows]),kn,w);cut=was["calibration"]["both, trees"]["cut"]
    return lambda k,raw=False:rj.score(d,X[k]) if raw else rj.score(d,X[k])>=cut
if __name__=="__main__":main()
