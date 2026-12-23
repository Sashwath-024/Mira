"""Filter with outside replies from many makers. The cut protects correct answers. See research/study968.md."""
import json,sys
import numpy as np
from . import score966 as s6,score965 as s5,reject964 as rj,bank962,encoder968 as e8
from .train962 import K,ROOT,target
from .score962 import retain
REPORT=ROOT/"reports/reject968.json";CALS=s6.CALS
s5.HASH["968"]=s5.s3.ex.RUN/"model968.npz";s5.ENC["968"]=e8.CKPT

def extra(which,role):
    ids,keep,x=bank962.read(which);ix=np.flatnonzero(keep&(ids[:,3]=="whole")&(ids[:,0]==role));text={}
    for p in bank962.OUT.glob(role+"_*.jsonl.gz"):text.update({r[2]:r[3] for r in bank962.load(p)})
    return ids[ix],np.asarray(x[ix],np.float32),[text[a] for a in ids[ix,5]]

def maker(name):
    """Company behind an outside release, so folds never split a company."""
    n=str(name).replace("_","/",1).split("/")[-1]
    for a,b in (("gpt","openai"),("claude","anthropic"),("gem","google"),("composer","cursor")):
        if n.startswith(a):return b
    return "".join(c for c in n.split("-")[0].split("/")[-1] if c.isalpha())

def main():
    confirm="--confirm" in sys.argv;data=s6.sets(True);data["maker cal"]=extra("makers","makercal")
    if confirm:data["confirm3"]=extra("confirm3","confirm3")
    L={t:s5.logits(data,t) for t in ("965","966","968")};mix={t:{k:s5.norm(.65*L[t][1][k]+.35*L[t][0][k]) for k in data} for t in L};acc={}
    for t in ("966","968"):
        a=s5.exact(data,mix[t],CALS);i=data["lhtb cal"][0];y=np.array([target(b) for b in i[:,4]]);m=y<K;a["lhtb cal"]=s6.balanced(i[m],(mix[t]["lhtb cal"][:,:K].argmax(1)==y)[m]);acc[t]=a
        print(t,{k:round(v,3) for k,v in a.items()},round(np.mean(list(a.values())),4))
    use="968" if np.mean(list(acc["968"].values()))>=np.mean(list(acc["966"].values()))-.01 else "966";Z=mix[use];print("classifier",use)
    one={t:{k:rj.summary(L[t][0][k],L[t][1][k],data[k][2]) for k in data} for t in L};X={k:np.c_[one["968"][k][:,:-2],one["966"][k]] for k in data}
    rows=[]
    for k in CALS:
        for part in ([k,"speech cal none","maker cal"] if k=="speech cal" else [k]):
            i=data[part][0];g=Z[part][:,:K].argmax(1)
            for j in range(len(i)):
                y=target(i[j,4])
                if (y<K or k!="team cal") and i[j,0]!="held":rows.append((part,j,y<K,k,i[j,4],i[j,2] if y<K else maker(i[j,4]),g[j]==y))
    src,rel,grp=(np.array([a[i] for a in rows]) for i in (3,4,5));kn,good=(np.array([a[i] for a in rows]) for i in (2,6));x=np.stack([X[a[0]][a[1]] for a in rows])
    fold=np.zeros(len(rows),int);rng=np.random.default_rng(968)
    for mask in (kn,~kn):u=sorted(set(grp[mask]));f=dict(zip(u,rng.permutation(len(u))%5));fold[mask]=[f[a] for a in grp[mask]]
    table={};full={}
    for pos in ("all known","correct only"):
        use_row=~kn|good if pos=="correct only" else np.ones(len(rows),bool);w=np.zeros(len(rows))
        for m in (kn&use_row,~kn):w[m]=rj.weights(src[m],rel[m])
        for kind in ("logistic","trees"):
            o=np.zeros(len(rows))
            for f in range(5):a=(fold!=f)&use_row;o[fold==f]=rj.score(rj.fit(kind,x[a],kn[a],w[a]),x[fold==f])
            cut=retain([o[good&(src==s)] for s in CALS]);ok=o>=cut;v=np.zeros(len(rows));v[~kn]=rj.weights(src[~kn],rel[~kn]);tag=pos+", "+kind;full[tag]=rj.fit(kind,x[use_row],kn[use_row],w[use_row])
            share=lambda m:{s:float(ok[m&(src==s)].mean()) for s in CALS if (m&(src==s)).any()}
            table[tag]=dict(cut=cut,correct_kept=share(good),wrong_kept=share(kn&~good),outside={s:float((ok*v)[~kn&(src==s)].sum()/v[~kn&(src==s)].sum()) for s in CALS if (~kn&(src==s)).any()})
            print(tag,round(np.mean(list(table[tag]["outside"].values())),4),json.dumps({a:{b:round(c,3) for b,c in table[tag][a].items()} for a in ("correct_kept","wrong_kept","outside")}))
    best=min(table,key=lambda t:np.mean(list(table[t]["outside"].values())));print("chosen",best)
    if confirm:
        was=json.loads(REPORT.read_text(encoding="utf-8"));assert was["chosen"]==best and was["classifier"]==use,"choice changed since freeze"
    accept=lambda k:rj.score(full[best],X[k])>=table[best]["cut"]
    out=dict(exact=acc,classifier=use,calibration=table,chosen=best,tests={},confirm={})
    for k in data:
        if "cal" in k or k=="confirm3":continue
        v=s5.test(data[k][0],Z[k],accept(k));v.pop("by",None);out["tests"][k]=v;print("test |",k,{a:b for a,b in v.items() if a in ("known","correct","kept","kept_correct") or a.startswith("accepted")})
    if confirm:
        from . import reject967 as r7
        from sklearn.metrics import roc_auc_score
        old=r7.rule(data);ok={"968":accept("confirm3"),"967":old("confirm3")};m=data["confirm3"][0][:,4]
        for n,a in ok.items():out["confirm"][n]=dict(accepted=[int(a.sum()),len(a)],by={str(b):[int(a[m==b].sum()),int((m==b).sum())] for b in sorted(set(m))});print("CONFIRM3",n,out["confirm"][n])
        # Amendment 1: compare the scores themselves, free of where each cut fell.
        out["separation"]={}
        for n,f in (("968",lambda k:rj.score(full[best],X[k])),("967",lambda k:old(k,True))):
            for name,(a,b) in {"confirm3":("SpeechMap","confirm3"),"bench":("bench","bench"),"AgentLogs":("AgentLogs","AgentLogs")}.items():
                y=np.array([target(c)<K for c in data[a][0][:,4]]);z=np.array([target(c)>=K for c in data[b][0][:,4]]);u,v=f(a)[y],f(b)[z];cut=np.quantile(u,.1)
                out["separation"][n+" "+name]=dict(auc=float(roc_auc_score(np.r_[np.ones(len(u)),np.zeros(len(v))],np.r_[u,v])),outside_at_90=float((v>=cut).mean()),n=[len(u),len(v)])
                print("SEPARATION",n,name,out["separation"][n+" "+name])
    REPORT.write_text(json.dumps(out,indent=1),encoding="utf-8",newline="\n")
if __name__=="__main__":main()
