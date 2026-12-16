"""Frozen selection. The reveal callback is the only access to answer scores."""
import numpy as np
from scipy.special import softmax
from .collect import ensure

N=10
ORDERS=("fixed","global","adaptive","challenge")
I,J=np.triu_indices(N,1)


def learn(rows):
    """Development data in canonical diagnostic order, environment x panel x source x type x class."""
    z=np.stack([np.take_along_axis(x,kind.argsort(-1)[...,None],axis=2) for x,kind in rows])
    ensure(z.shape==(2,8,N,N,N),"expected balanced development")
    # Difference between candidate i and candidate j on true i. Diagonal is unused.
    avg=z.mean(1).transpose(0,2,1,3)
    m=avg.diagonal(axis1=-2,axis2=-1)[...,None]-avg
    reverse=m.swapaxes(-1,-2)
    gap=.5*(m+reverse)
    center=.5*(m-reverse)
    # Shrink per-task offsets to the pair average and then toward zero.
    off=center.mean(0)
    off=.5*off+.25*off.mean(0,keepdims=True)
    stability=abs(center[0]-center[1])+abs(gap[0]-gap[1])
    strong=np.maximum(gap.min(0),0)/(1+stability)
    trust=.25+.75*strong/(.4+strong)
    # Correlations of residual true-label margins across probes within source and mode.
    own=np.stack([z[:,:,i,:,i] for i in range(N)],axis=2)
    residue=own-z.mean(-1)
    residue-=residue.mean(1,keepdims=True)
    mat=residue.reshape(-1,N)
    norm=mat/np.maximum(1e-9,np.linalg.norm(mat,axis=0))
    corr=np.abs(norm.T@norm)
    np.fill_diagonal(corr,0.)
    return dict(offset=off,reliability=trust,robust=strong,utility=np.maximum(gap.mean(0),0),corr=corr)


def aggregate(values,kinds,tab):
    """Reconsider all previous margins whenever another diagnostic is revealed."""
    ids=np.asarray(kinds,int)
    x=np.asarray(values)
    active=(x!=0).any(1)
    sim=tab["corr"][np.ix_(ids,ids)]
    independence=1/(1+sim@active.astype(float))
    weight=tab["reliability"][ids]*independence[:,None,None]*active[:,None,None]
    evidence=x[:,:,None]-x[:,None,:]-tab["offset"][ids]
    pair=(weight*np.clip(evidence,-2.,2.)).sum(0)
    # Normalize per pair with a small ridge, preserve a common total evidence scale.
    pair=pair/(.5+weight.sum(0))*np.sum(independence*active)
    return pair.mean(1)


def choose(mode,prior,used,types,tab):
    p=softmax(prior/2)
    outer=np.outer(p,p)
    if mode=="global":
        value=tab["utility"][:,I,J].mean(1)
    elif mode=="adaptive":
        value=tab["utility"][:,I,J]@outer[I,J]
    else:
        leader=int(prior.argmax())
        # Reserve mass for rivals even if current scores strongly favor the leader.
        prob=p.copy()
        prob[leader]=0.
        rival=.8*prob/max(prob.sum(),1e-15)+.2*(np.arange(N)!=leader)/(N-1)
        value=tab["robust"][:,leader]@rival
        value=value/(1+tab["corr"][:,types[used]].sum(1))
    value=value[types].copy()
    value[used]=-np.inf
    return int(value.argmax())


def route(mode,types,reveal,tab):
    used=[]
    values=[]
    trajectory=[]
    prior=np.zeros(N)
    for i in range(8):
        j=i if i<4 or mode=="fixed" else choose(mode,prior,used,types,tab)
        ensure(j not in used,"repeated probe")
        x=reveal(j)
        used.append(j)
        values.append(x)
        raw=np.sum(values,axis=0)
        robust=aggregate(values,types[used],tab)
        prior=robust if mode=="challenge" else raw
        trajectory.append([raw,robust])
    return np.array(used),np.array(trajectory)


def score(x,kinds,tab):
    result={}
    orders={}
    for mode in ORDERS:
        order=np.empty((*x.shape[:2],8),int)
        traj=np.empty((*x.shape[:2],8,2,N))
        for p,m in np.ndindex(x.shape[:2]):
            order[p,m],traj[p,m]=route(mode,kinds[p,m],lambda j:x[p,m,j],tab)
        orders[mode]=order
        result[mode]=traj[:,:,:,int(mode=="challenge")]
        if mode=="fixed":
            result["weighted"]=traj[:,:,:,1]
        if mode=="challenge":
            result["selected_raw"]=traj[:,:,:,0]
    return result,orders


def select(x,order):
    if x.ndim==4:
        return np.take_along_axis(x,order[...,None],axis=2)
    return np.take_along_axis(x,order,axis=2)
