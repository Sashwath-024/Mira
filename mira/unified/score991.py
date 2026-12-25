"""Choose the version mix and company source on held-out data, refit the filter, then score the final once with --final."""
import json,sys
from collections import Counter
import numpy as np
from . import encoder963 as en,encoder991 as e1,net991 as n1,net990 as n0,score965 as s5,score966 as s6,score972 as s2,company969 as co,tiers969 as t9,tiers970 as t0,collect991 as c1
from .train962 import K,FAM,ROOT,target,torch,ro
from .collect969 import company
REPORT=ROOT/"reports/tiers991.json";NAME=(*s2.NAME,"other");COM=c1.OUT/"encoder-company.npz"
CODING=("lhtb cal","tau","claw","android");EVERY=("prv cal","mix cal");CHECK=("speech cal","bench cal");CALS=(*t0.CALS,*EVERY)
s5.HASH["991"]=n1.ART;s5.ENC["991"]=e1.CKPT
n7=s2.n7;n6=lambda a:n7(a[:,:6])

def encoder(sets,tag="991",ckpt=e1.CKPT,com=COM):
    """Version and company log probabilities in one pass. Versions go to the shared cache."""
    path=s5.OUT/f"logits-{tag}.npz";V=dict(np.load(path)) if path.exists() else {};C=dict(np.load(com)) if com.exists() else {};m=None
    for k,(_,_,ts) in sets.items():
        if k in V and k in C and len(V[k])==len(ts)==len(C[k]):continue
        m=m or en.trained(ckpt);seqs=en.tok(ts);jobs=[]
        for i,s in enumerate(seqs):
            q=min(3,max(1,-(-len(s)//en.LEN)));jobs+=[(i,s[a:a+en.LEN]) for a in {int(x) for x in np.linspace(0,max(0,len(s)-en.LEN),q)}]
        jobs.sort(key=lambda j:-len(j[1]));v=np.zeros((len(ts),K+1));c=np.zeros((len(ts),7));n=np.zeros(len(ts))
        with torch.no_grad(),torch.autocast("cuda",dtype=torch.bfloat16):
            for i in range(0,len(jobs),64):
                b=jobs[i:i+64];a,f=m(*en.batch([s for _,s in b]));a=a.float().log_softmax(1).cpu().numpy();f=f.float().log_softmax(1).cpu().numpy()
                for (j,_),p,q in zip(b,a,f):v[j]+=p;c[j]+=q;n[j]+=1
        V[k]=(v/n[:,None]).astype(np.float32);C[k]=(c/n[:,None]).astype(np.float32);print("read",k,len(ts),flush=True);np.savez(path,**V);np.savez(com,**C)
    return {k:n7(C[k]) for k in sets}

def sources():
    d=s2.sources();d.pop("yale",None);from .collect972 import read
    d.update(read());p=c1.read("pool")
    def quiet(v):
        i=v[0].copy();i[i[:,4]=="qwen3.8-max-undated",0]="held";return i,v[1],v[2]
    d["prv cal"]=quiet(p["prv"]);d["mix cal"]=quiet(tuple(np.concatenate([p[a][j] for a in ("zem","earth")]) if j<2 else p["zem"][2]+p["earth"][2] for j in range(3)));return d

def versions(d):
    L={t:s5.logits(d,t) for t in ("970","991")};S={"970 mix 0.65":("970",.65),**{f"991 mix {w}":("991",w) for w in (.35,.5,.65,.8)}};acc={}
    for n,(t,w) in S.items():
        Z={k:s5.norm(w*L[t][1][k]+(1-w)*L[t][0][k]) for k in CALS};acc[n]=t0.accuracy(d,Z)
        for s in EVERY:i=d[s][0];y=np.array([target(b) for b in i[:,4]]);m=y<K;acc[n][s]=s6.balanced(i[m],(Z[s][:,:K].argmax(1)==y)[m])
        print(n,{k:round(v,3) for k,v in acc[n].items()},round(np.mean(list(acc[n].values())),4))
    best=max(acc,key=lambda n:np.mean(list(acc[n].values())));return acc,best,S[best],L

def companies(d,net,enc,L,mix):
    Z={k:s5.norm(mix[1]*L[mix[0]][1][k]+(1-mix[1])*L[mix[0]][0][k]) for k in d}
    mass={k:np.c_[np.stack([np.logaddexp.reduce(Z[k][:,:K][:,FAM[:K]==f],1) for f in range(6)],1),Z[k][:,K]] for k in d}
    A={"970 network":co.predict(d,co.ART970),"991 network":net,"991 encoder":enc,"991 versions":{k:n7(v) for k,v in mass.items()}};names=list(A);C=dict(A)
    for i,a in enumerate(names):
        for b in names[i+1:]:C[f"{a} + {b}"]={k:n7(.5*A[a][k]+.5*A[b][k]) for k in d}
    T={}
    for n,z in C.items():
        R={k:n0.recall(np.array([company(m) for m in d[k][0][:,4]]),z[k]) for k in (*CODING,*EVERY,*CHECK)};g=lambda ks:float(np.mean([np.mean(list(R[k].values())) for k in ks]))
        T[n]=dict(score=(g(CODING)+g(EVERY))/2,coding=g(CODING),everyday=g(EVERY),check=g(CHECK),by_source=R)
    ok=[n for n in T if T[n]["check"]>=T["970 network"]["check"]-.02];best=max(ok,key=lambda n:T[n]["score"])
    for n,v in T.items():print(f"{n:32s}",*(round(v[k],3) for k in ("score","coding","everyday","check")),"" if n in ok else "(dropped)","<- chosen" if n==best else "")
    for n in ("970 network",best):[print("  ",n,k,{a:round(b,2) for a,b in v.items()}) for k,v in T[n]["by_source"].items()]
    return T,best,C[best]

def table(ids,r,k):
    y,c,_=t9.truth(ids);V,G=r["version"][k],r["top"][k];ex=r["exact"](k);mk=r["maker"](k)&~ex;out={};lab=ids[:,4];grp=ids[:,2]
    for l in sorted(set(lab)):
        q=lab==l;tk,inv=np.unique(grp[q],return_inverse=True);ix=np.random.default_rng(991).integers(len(tk),size=(1000,len(tk)));n=np.bincount(inv);ci=lambda h:np.quantile(np.bincount(inv,h[q].astype(float),len(tk))[ix].sum(1)/n[ix].sum(1),[.025,.975]).round(3).tolist()
        out[str(l)]=dict(replies=int(q.sum()),company_top=int((q&(G==c)).sum()),company_interval=ci(G==c),version_top=int((q&(V==y)).sum()),version_interval=ci(V==y),exact_right=int((q&ex&(V==y)).sum()),exact_wrong=int((q&ex&(V!=y)).sum()),company_right=int((q&mk&(G==c)).sum()),company_wrong=int((q&mk&(G!=c)).sum()),
            called=[[NAME[a],v] for a,v in Counter(G[q].tolist()).most_common(3)],versions=[[ro.KNOWN[a],v] for a,v in Counter(V[q].tolist()).most_common(3)])
    return out

def main():
    final="--final" in sys.argv;d=sources();enc=encoder(d);net=n1.predict(d);acc,ver,mix,L=versions(d);T,comp,score=companies(d,net,enc,L,mix)
    if final:
        f=c1.read("final");d.update(f);enc=encoder(d);net=n1.predict(d);L={t:s5.logits(d,t) for t in ("970","991")};was=json.loads(REPORT.read_text(encoding="utf-8"));assert (was["version"],was["company"])==(ver,comp),"choice changed since freeze";_,_,score=companies(d,net,enc,L,mix)
    old=t9.system(d,t0.CALS,"970",.65,co.ART970,True);new=t9.system(d,CALS,mix[0],mix[1],co.ART970,True,net=score);out=dict(version=ver,company=comp,version_scores=acc,company_scores=T,cuts=new["cuts"],calibration=new["calibration"],tests={})
    if final:assert np.allclose(was["cuts"],new["cuts"],atol=1e-6),"cuts changed since freeze"
    for k in d:
        if k=="alisher" or "cal" in k and k not in EVERY or k in t0.CALS:continue
        out["tests"][k]={n:t9.outcome(d[k][0],r["version"][k],r["top"][k],r["exact"](k),r["maker"](k)) for n,r in (("970",old),("991",new))};print("test |",k,"(in calibration)" if k in EVERY else "")
        for g in out["tests"][k]["991"]:[print("  ",n,g,out["tests"][k][n][g]) for n in ("970","991")]
    if final:
        out["final"]={n:dict(answers=t9.outcome(d["alisher"][0],r["version"]["alisher"],r["top"]["alisher"],r["exact"]("alisher"),r["maker"]("alisher")),by=table(d["alisher"][0],r,"alisher")) for n,r in (("970",old),("991",new))}
        for n,v in out["final"].items():print("FINAL",n);[print("  ",a,b) for a,b in v["answers"].items()];[print("     ",a,b) for a,b in v["by"].items()]
    REPORT.write_text(json.dumps(out,indent=1),encoding="utf-8",newline="\n")
if __name__=="__main__":main()
