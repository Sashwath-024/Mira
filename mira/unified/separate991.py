"""After study 991: can Kimi and Qwen be told from Claude and GLM inside one source and across sources? Reads the used final."""
import numpy as np,torch
from . import collect991 as c1
ids,x=c1.raw("pool");x=x.astype(np.float32);sd=x.std(0)+1e-3;mu=x.mean(0);X=torch.tensor(np.clip((x-mu)/sd,-5,5)).cuda()
src=ids[:,3];lab=ids[:,4];g=ids[:,2]
def fit(tr,te,y):
    a=X[tr];t=torch.tensor(y[tr]*2.-1).float().cuda();w=torch.tensor(np.where(y[tr],.5/max(1,y[tr].sum()),.5/max(1,(~y[tr]).sum()))*len(tr)).float().cuda()
    A=a*w.sqrt()[:,None];G=A@A.T;al=torch.linalg.solve(G+X.shape[1]*3*torch.eye(len(tr)).cuda(),t*w.sqrt());s=(X[te]@(A.T@al)).cpu().numpy();return s
def auc(s,y):
    r=s.argsort().argsort();n=y.sum();return (r[y].sum()-n*(n-1)/2)/(n*(~y).sum()) if 0<n<len(y) else np.nan
rng=np.random.default_rng(0);S=["ntl:adisak/name-that-llm-generated-passages-18-models","ntl:elliotthankinson/ntl-exact-gens-v3","ntl:willrice/name-that-llm-openrouter-harvest","ntl:markbarney/ntl-matched-passages-five-models-1k","ntl:arxitekton/ntl-claude-gen-v2","prv"]
def cut(q,n=2500):q=np.flatnonzero(q);return rng.permutation(q)[:n]
fi,fx=c1.raw("final");n0=len(ids)
X=torch.cat((X,torch.tensor(np.clip((fx.astype(np.float32)-mu)/sd,-5,5)).cuda()));lab=np.r_[ids[:,4],fi[:,4]];src=np.r_[src,np.full(len(fi),"alisher")];g=np.r_[g,fi[:,2]];tr=np.r_[ids[:,1]=="train",np.zeros(len(fi),bool)]
lab=np.where(lab=="qwen3.8-max-undated","qwen3.8-max-0902",lab)
for a,bs in (("kimi-k3",("claude-fable-5","claude-opus-5","claude-sonnet-5")),("kimi-k3",("glm-5.3","glm-5.3-flash")),("qwen3.8-max-0902",("claude-fable-5","claude-opus-5","claude-sonnet-5"))):
    y=lab==a;q=y|np.isin(lab,bs);i=np.flatnonzero(q&(src=="alisher"));u=np.unique(g[i]);f=dict(zip(u,rng.integers(5,size=len(u))));k=np.array([f[v] for v in g[i]]);z=np.zeros(len(i))
    for j in range(5):z[k==j]=fit(i[k!=j],i[k==j],y)
    o=cut(q&tr,6000);print(a,"vs",bs[0],len(i),"groups",len(u),"inside %.2f other sources %.2f"%(auc(z,y[i]),auc(fit(o,i,y),y[i])))
import csv
from collections import Counter
R=list(csv.DictReader(open(c1.OUT/c1.FINAL,encoding="utf-8-sig",newline="")));print(R[0].keys())
for m in("kimi-k3","qwen3.8-max","gpt-6-astra"):print(m,Counter((r["evidence_tier"],r.get("returned_model",""),r.get("provider","")) for r in R if r["model"]==m).most_common(6))
