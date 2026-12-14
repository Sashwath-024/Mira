"""Counterfactual replay on a complete pool. Routing never reads an unselected outcome."""
import numpy as np
from scipy.special import softmax, log_softmax
from .tasks import C,KINDS
from .fit import split

BUDGETS=C["budgets"]
POLICIES=("random","fixed","adaptive")


def likelihood(outcomes,usable,train):
    counts=np.ones((8,5,4))
    for m in range(5):
        for p in train:
            for k in range(8):
                if usable[m,p,k]:
                    counts[k,m,outcomes[m,p,k]]+=1
    return counts/counts.sum(axis=-1,keepdims=True)


def gain(table,prior):
    mix=prior@table
    return np.sum(prior[:,None]*table*np.log2(table/mix[:,None,:]),axis=(1,2))


def select(table,observe,adaptive):
    prior=np.full(5,.2)
    choices=[]
    for _ in range(8):
        g=gain(table,prior)
        g[choices]=-np.inf
        k=int(np.argmax(g))
        choices.append(k)
        if adaptive:
            z=observe(k)
            if z is not None:
                prior*=table[k,:,z]
                prior/=prior.sum()
    return choices


def schedule(features):
    z=features["outcome"].reshape(5,10,8)
    mask=features["usable"][:,1].reshape(5,10,8)
    plans={}
    for f in range(10):
        train,cal,test=split(f)
        table=likelihood(z,mask,train)
        rank=select(table,None,False)
        rng=np.random.default_rng(C["seed"]+f)
        random=np.array([rng.permutation(8) for _ in range(C["random_orders"])])
        for p in cal+test:
            for m in range(5):
                def reveal(k):
                    return z[m,p,k] if mask[m,p,k] else None
                plans[f,p,m]={"fixed":np.array([rank]),"random":random,
                              "adaptive":np.array([select(table,reveal,True)])}
    return plans


def accumulate(logits,order,n):
    # One A only, then pairs. Sum in canonical order to remove floating point ordering differences.
    if n==1:
        return logits[order[:,0],0]
    return logits[np.sort(order[:,:n//2],axis=1),1].sum(1)


def calibrate(logits):
    # panels x sources x order draws x classes
    def loss(t):
        return -np.diagonal(log_softmax(logits/t,axis=-1),axis1=1,axis2=3).mean()
    return min(C["calibration_grid"],key=loss)


def replay(logits,plans,policy,n):
    original=[]
    scaled=[]
    temperatures=[]
    for f in range(10):
        _,cal,test=split(f)
        tensors=np.stack([[accumulate(logits[f,m,p],plans[f,p,m][policy],n)
                           for m in range(5)] for p in cal+test])
        temp=calibrate(tensors[:-1])
        original.append(tensors[-1])
        scaled.append(tensors[-1]/temp)
        temperatures.append(temp)
    return np.array(original),np.array(scaled),temperatures


def spend(plans,rows,policy,n):
    totals=[]
    for f in range(10):
        for m in range(5):
            for order in plans[f,f,m][policy]:
                selected=[rows[m,f,order[i//2],i%2] for i in range(n)]
                totals.append([sum(r[j] for r in selected) for j in (3,4,5)])
    tokens,calls,output=np.mean(totals,axis=0)
    return {"mean_tokens":float(tokens),"mean_calls":float(calls),
            "mean_input":float(tokens-output),"mean_output":float(output)}
