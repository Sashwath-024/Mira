"""Pilot 8 comparison with candidate count inferred from reference input."""
import numpy as np
from mira.pilot8.features import properties,cosine,surface

def compare(refs,queries,task):
    """refs is candidate count × draws. Return comparisons [queries, candidate, features]."""
    size=len(refs)
    draws=len(refs[0])
    refs=[t for pair in refs for t in pair]
    n=len(refs)
    texts=refs+list(queries)
    good=np.array(list(map(bool,texts)))
    props=np.array([properties(t,task) for t in texts],float)
    key=np.array(texts,dtype=object)
    norm=np.array([" ".join(t.casefold().split()) for t in texts],dtype=object)
    def eq(x):
        return (x[:,None]==x[None,:]).astype(float)
    similarity=np.stack([cosine(texts,1,5),cosine(texts,3,5),cosine(list(norm),1,3),
                         cosine([surface(t) for t in texts],1,4),
                         eq(key),eq(norm)],-1)
    valid=good[:n].reshape(size,draws)
    ok=valid.any(1)
    count=valid.sum(1).clip(min=1)
    def average(x):
        v=x.reshape(len(x),size,draws,-1)
        return (v*valid[None,:,:,None]).sum(2)/count[None,:,None]
    sims=average(similarity[n:,:n])
    diff=average(abs(props[n:,None]-props[None,:n]))
    # Two exchangeable references supply a same-model consistency estimate.
    idx=np.arange(n).reshape(size,draws)
    selfsim=similarity[idx[:,0],idx[:,-1]]
    if draws==1:
        selfsim[:]=0
    selfsim=np.where(valid.all(1)[:,None],selfsim,0.)
    # Reference-to-other-reference affinity captures how generic each candidate is.
    peer=average(similarity[:n,:n])
    other=ok[None,:]&(np.arange(n)[:,None]//draws!=np.arange(size))
    generic=(peer*other[:,:,None]).sum(1)/other.sum(1,keepdims=True).clip(min=1)
    generic=average(generic[None])[0]
    def centered(x):
        return x-(x*ok[None,:,None]).sum(1,keepdims=True)/max(1,ok.sum())
    rel=centered(sims)
    sf=[sims,rel,sims-generic,sims-selfsim,rel*selfsim,rel*(1-generic),
        rel/(.1+np.sqrt((rel**2*ok[None,:,None]).sum(1,keepdims=True)/max(1,ok.sum())))]
    shape=np.concatenate([diff,centered(diff)],-1)
    text=np.concatenate([a[:,:,:4] for a in sf],-1)
    exact=np.concatenate([a[:,:,4:] for a in sf],-1)
    # Constant dimensions across candidates cannot change a ranking.
    return dict(full=np.concatenate([shape,text,exact],-1),no_exact=np.concatenate([shape,text],-1),
                shape=shape,cosine=sims[:,:,0],ok=good[n:,None]&ok[None,:])
