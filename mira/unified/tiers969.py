"""Exact version, company only, or unknown. Final sets are read only with --final. See research/study969.md."""
import json,sys
import numpy as np
from . import score966 as s6,score965 as s5,reject964 as rj,reject967 as r7,reject968 as r8,bank969,company969 as co
from .train962 import K,FAM,ROOT,target
from .collect969 import company
REPORT=ROOT/"reports/tiers969.json";CALS=(*s6.CALS,"nebcal","tau");AIM=.8
GROUP=("listed","unlisted, same company","other company")

def truth(ids):
    y=np.array([target(a) for a in ids[:,4]]);c=np.array([company(a) for a in ids[:,4]]);return y,c,np.where(y<K,0,np.where(c<6,1,2))

def weigh(src,grp,rel):
    """Half listed, a quarter each other group, then releases equally, for every source."""
    w=np.zeros(len(src))
    for s in set(src):
        part={g:(.5,.25,.25)[g] for g in set(grp[src==s])}
        for g,v in part.items():
            rs=set(rel[(src==s)&(grp==g)])
            for a in rs:m=(src==s)&(grp==g)&(rel==a);w[m]=v/sum(part.values())/len(rs)/m.sum()
    return w

def lowest(score,right,w,aim):
    """Lowest cut whose accepted rows reach the aimed share right."""
    o=np.argsort(-score,kind="stable");p=np.cumsum((w*right)[o])/np.cumsum(w[o]);ok=np.flatnonzero(p>=aim);ok=ok[ok>=50]
    return float(score[o][ok[-1]]) if len(ok) else float("inf")

def outcome(ids,version,comp,ex,cm):
    """Counts of each answer for each kind of reply."""
    y,c,g=truth(ids);cm=cm&~ex;out={}
    for j,n in enumerate(GROUP):
        m=g==j
        if m.any():out[n]=dict(replies=int(m.sum()),exact_right=int((m&ex&(version==y)).sum()),exact_wrong=int((m&ex&(version!=y)).sum()),exact_wrong_same_company=int((m&ex&(version!=y)&(FAM[version]==c)).sum()),
            company_right=int((m&cm&(comp==c)).sum()),company_wrong=int((m&cm&(comp!=c)).sum()),unknown=int((m&~ex&~cm).sum()),top_exact=int((m&(version==y)).sum()),top_company=int((m&(comp==c)).sum()))
    return out

def system(data,cals=CALS,tag="966",mix=.65,art=co.ART,by_source=False,net=None):
    """Fit the three answers on calibration sources. With by_source, each source is scored by models that never saw it."""
    L={t:s5.logits(data,t) for t in ("965",tag)};Z={k:s5.norm(mix*L[tag][1][k]+(1-mix)*L[tag][0][k]) for k in data};forced=net is not None;net=net or co.predict(data,art)
    one={t:{k:rj.summary(L[t][0][k],L[t][1][k],data[k][2]) for k in data} for t in L}
    mass={k:np.stack([np.logaddexp.reduce(Z[k][:,:K][:,FAM[:K]==f],1) for f in range(6)],1) for k in data};n6=lambda a:a-np.logaddexp.reduce(a,1,keepdims=True)
    C={"version mix":{k:n6(mass[k]) for k in data},"company network":{k:n6(net[k][:,:6]) for k in data}};C["average"]={k:n6(.5*C["version mix"][k]+.5*C["company network"][k]) for k in data}
    parts=[(s,p) for s in cals for p in ([s,"speech cal none","maker cal"] if s=="speech cal" else [s])];acc={}
    for n,z in C.items():
        acc[n]={}
        for s in cals:
            h=[];w=[]
            for p in [p for a,p in parts if a==s]:_,c,g=truth(data[p][0]);m=(c<6)&(data[p][0][:,0]!="held");h.append((z[p].argmax(1)==c)[m]);w.append(g[m])
            h,w=np.concatenate(h),np.concatenate(w);acc[n][s]=float(np.mean([h[w==j].mean() for j in set(w)]))
        print("company",n,{a:round(b,3) for a,b in acc[n].items()},round(np.mean(list(acc[n].values())),4))
    use="company network" if forced else max(acc,key=lambda n:np.mean(list(acc[n].values())));print("company source",use);D=C[use]
    X={k:np.c_[one[tag][k][:,:-2],one["965"][k],net[k],np.sort(D[k],1)[:,-1],D[k].max(1)-np.sort(D[k],1)[:,-2],(D[k].argmax(1)==FAM[Z[k][:,:K].argmax(1)]).astype(float)] for k in data}
    V={k:Z[k][:,:K].argmax(1) for k in data};G={k:D[k].argmax(1) for k in data}
    src=[];rel=[];grp=[];fold=[];ex=[];cm=[];x=[]
    for s,p in parts:
        i=data[p][0];y,c,g=truth(i);m=(i[:,0]!="held")&~((s=="team cal")&(y==K))
        src+=[s]*m.sum();rel+=[str(a) for a in i[m,4]];grp+=g[m].tolist();fold+=[str(q) if a==0 else str(l) if a==1 else r8.maker(l) for q,l,a in zip(i[m,2],i[m,4],g[m])];ex+=(V[p]==y)[m].tolist();cm+=(G[p]==c)[m].tolist();x.append(X[p][m])
    src,rel,grp,key,ex,cm,x=np.array(src),np.array(rel),np.array(grp),np.array(fold),np.array(ex),np.array(cm),np.vstack(x);w=weigh(src,grp,rel);f=np.zeros(len(src),int);rng=np.random.default_rng(969)
    for j in range(3):
        u=sorted(set(key[grp==j]));d=dict(zip(u,rng.permutation(len(u))%5));f[grp==j]=[d[a] for a in key[grp==j]]
    if by_source:f=np.array([cals.index(a) for a in src])
    oof={};full={}
    for n,t in (("exact",ex),("company",cm)):
        o=np.zeros(len(t))
        for j in range(f.max()+1):o[f==j]=rj.score(rj.fit("trees",x[f!=j],t[f!=j],w[f!=j]),x[f==j])
        oof[n]=o;full[n]=rj.fit("trees",x,t,w)
    m=src!="lhtb cal";a=lowest(oof["exact"][m],ex[m],w[m],AIM);left=m&(oof["exact"]<a);b=lowest(oof["company"][left],cm[left],w[left],AIM);print("cuts",a,b)
    shown={}
    for s in cals:
        shown[s]={}
        for j,n in enumerate(GROUP):
            q=(src==s)&(grp==j)
            if q.any():
                e=oof["exact"]>=a;k=~e&(oof["company"]>=b);v=lambda z:round(float((w*z)[q].sum()/w[q].sum()),3);shown[s][n]=dict(exact_right=v(e&ex),exact_wrong=v(e&~ex),company_right=v(k&cm),company_wrong=v(k&~cm),unknown=v(~e&~k))
        print("cal",s,shown[s])
    return dict(company=acc,source=use,cuts=[a,b],calibration=shown,version=V,top=G,exact=lambda k:rj.score(full["exact"],X[k])>=a,maker=lambda k:rj.score(full["company"],X[k])>=b,Z=Z)

def main():
    final="--final" in sys.argv;data=s6.sets(True);data["maker cal"]=r8.extra("makers","makercal");data.update(bank969.read("cal"))
    if final:data.update(bank969.read("final"));data["confirm4"]=r8.extra("confirm4","confirm4")
    r=system(data);use,(a,b),V,G=r["source"],r["cuts"],r["version"],r["top"];out={k:r[k] for k in ("company","source","cuts","calibration")}|dict(tests={},baseline={})
    if final:was=json.loads(REPORT.read_text(encoding="utf-8"));assert was["source"]==use and np.allclose(was["cuts"],[a,b],atol=1e-6),"choice changed since freeze"
    old=r7.rule(data);none=lambda k:np.zeros(len(V[k]),bool)
    for k in data:
        if "cal" in k or k in CALS:continue
        e=r["exact"](k);c=r["maker"](k)
        out["tests"][k]=outcome(data[k][0],V[k],G[k],e,c);out["baseline"][k]=outcome(data[k][0],V[k],FAM[V[k]],old(k),none(k))
        print("test |",k);[print("   969",n,v,"\n   967",n,out["baseline"][k][n]) for n,v in out["tests"][k].items()]
        if k=="program":
            y,cc,g=truth(data[k][0]);task=data[k][0][:,2];u=sorted(set(task));ix=np.random.default_rng(969).integers(len(u),size=(2000,len(u)));table={}
            for n,h,q in (("top exact, listed",V[k]==y,g==0),("top company, listed",G[k]==cc,g==0),("exact right, listed",e&(V[k]==y),g==0),("exact or company right, listed",np.where(e,FAM[V[k]]==cc,c&(G[k]==cc)),g==0)):
                num=np.array([h[q&(task==a)].sum() for a in u]);den=np.array([(q&(task==a)).sum() for a in u]);table[n]=[int(num.sum()),int(den.sum()),*np.quantile(num[ix].sum(1)/den[ix].sum(1),[.025,.975]).round(3).tolist()]
            out["intervals"]=table;print(table);lab=data[k][0][:,4]
            out["by"]={str(l):dict(replies=int((lab==l).sum()),top_exact=int((V[k]==y)[lab==l].sum()),exact=int((e&(V[k]==y))[lab==l].sum()),exact_wrong=int((e&(V[k]!=y))[lab==l].sum()),top_company=int((G[k]==cc)[lab==l].sum()),company=int((c&~e&(G[k]==cc))[lab==l].sum()),company_wrong=int((c&~e&(G[k]!=cc))[lab==l].sum())) for l in sorted(set(lab))}
            for l,v in out["by"].items():print("  by",l,v)
    REPORT.write_text(json.dumps(out,indent=1),encoding="utf-8",newline="\n")
if __name__=="__main__":main()
