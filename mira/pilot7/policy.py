"""Greedy diagnostics from known development margins only."""
import numpy as np
from scipy.special import softmax
from .collect import ensure

POLICIES=("fixed","global","adaptive","weak","portfolio")
I,J=np.triu_indices(10,1)


def learn(z,kind):
    ensure(z.shape==(12,10,10,10) and kind.shape==z.shape[:-1],"development only")
    x=np.take_along_axis(z,kind.argsort(2)[...,None],axis=2)
    # Average the two signed true-versus-rival margins within each instruction.
    a=x.transpose(0,2,1,3)
    pair=(a[:,:,I,I]-a[:,:,I,J]+a[:,:,J,J]-a[:,:,J,I])/2
    parts=np.stack([pair[i::2].mean(0) for i in range(2)])
    utility=parts.mean(0).clip(min=0)
    stable=(parts.mean(0)-.25*abs(parts[0]-parts[1])).clip(min=0)
    weight=1/(.1+utility.mean(0))
    return utility,stable,weight


def route(kind,observe,policy,table):
    ensure(policy in POLICIES,"policy")
    utility,stable,weight=table
    n=len(kind)
    idx=np.arange(n)
    order=np.empty_like(kind)
    used=np.zeros_like(kind,dtype=bool)
    total=np.zeros((n,10))
    covered=np.zeros((n,len(I)))
    for step in range(10):
        if step<2 or policy=="fixed":
            slot=np.full(n,step)
        else:
            p=softmax(total,axis=1)
            mass=p[:,I]*p[:,J]
            if policy=="global":
                value=np.broadcast_to(utility.mean(1),(n,10))
            elif policy=="adaptive":
                value=mass@utility.T
            else:
                priorities=weight/(1+covered)
                if policy=="weak":
                    priorities=priorities*(.9*mass+.001)
                value=priorities@stable.T
            slot=np.where(used,-np.inf,value[idx[:,None],kind]).argmax(1)
        order[:,step]=slot
        used[idx,slot]=True
        covered+=stable[kind[idx,slot]]
        total+=observe(idx,slot)
    ensure(used.all(),"repeated probe")
    return order


def sequence(b,policy,table):
    z=b["z"].reshape(-1,10,10)
    kind=b["kind"].reshape(-1,10)
    return route(kind,lambda i,s:z[i,s],policy,table).reshape(b["kind"].shape)


def mask(cost,order,budget):
    if budget<=10:
        return (order.argsort(2)<budget)
    # The next slot is affordable iff the *previous* cumulative spend leaves 1024.
    charges=np.take_along_axis(cost,order,2)
    keep=(charges.cumsum(2)-charges+1024<=budget)
    return np.take_along_axis(keep,order.argsort(2),2)
