"""Development-derived pairwise utility and causal held-out replay."""
import numpy as np
from scipy.special import softmax,log_softmax
from .tasks import C
from .train import split

N=8
BUDGETS=C["budgets"]
POLICIES=("random","fixed","targeted")


def temperature(x):
    """x: panel, actual source, seeded order, class."""
    def loss(t):
        return -np.diagonal(log_softmax(x/t,axis=-1),axis1=1,axis2=3).mean()
    return min(C["temperature"],key=loss)


def cube(keys,env):
    """Order panel, label, diagnostic, independent draw, arm."""
    indices=sorted((p,m,k,r,v,i) for i,(e,m,p,k,r,v) in enumerate(keys) if e==env)
    dims={"native":(16,N,8,2,2),"plain":(4,N,8),"cpu":(1,N,8),"shift":(16,N,8)}
    return np.array([row[-1] for row in indices]).reshape(dims[env])


def pair_value(dev):
    # Relative expected score for each true side, averaged over dev panels, repeats and arms.
    # These are discriminative logit margins, not empirical KL divergences.
    avg=dev.mean(axis=(0,3,4)).transpose(1,0,2)
    margin=np.diagonal(avg,axis1=1,axis2=2)[:,:,None]-avg
    bilateral=np.maximum(0,(margin+margin.transpose(0,2,1))/2)
    # Equal pseudo-exposure from the eight diagnostic types shrinks noisy estimates.
    return .5*bilateral+.5*bilateral.mean(axis=0,keepdims=True)


def pick(table,prob,used):
    pair_mass=np.outer(prob,prob)
    np.fill_diagonal(pair_mass,0.)
    if pair_mass.sum()<1e-18:
        pair_mass=np.ones((N,N))-np.eye(N)
    gains=np.einsum("kij,ij->k",table,pair_mass)/pair_mass.sum()
    gains[used==1]*=.5
    gains[used>=2]=-np.inf
    return int(np.argmax(gains))


def route(table,reveal,temps,adaptive):
    used=np.zeros(8,dtype=int)
    evidence=np.zeros(N)
    result=[]
    prob=np.ones(N)/N
    for i in range(16):
        k=pick(table,prob,used)
        item=2*k+used[k]
        result.append(int(item))
        used[k]+=1
        if adaptive:
            evidence+=reveal(int(item))
            prob=softmax(evidence/temps[i])
    return np.array(result)


def sequence(x,order):
    """x: panel × label × diagnostic × draw × arm × evidence. Reveal ordered pairs."""
    flat=x.reshape(*x.shape[:2],16,2,-1)
    p,m=np.indices(order.shape[:2])
    return flat[p[:,:,None,None],m[:,:,None,None],order]


def sum_scores(seq,n):
    if n==1:
        return seq[:,:,:,0,0,:]
    return seq[:,:,:,:n//2].sum(axis=(3,4))


def random_orders():
    rng=np.random.default_rng(C["seed"])
    base=np.array([[rng.permutation(16) for _ in range(C["orders"])] for _ in range(16)])
    return np.repeat(base[:,None],N,axis=1)


def schedules(fusion,order):
    plans={"random":order,"fixed":np.zeros((16,N,1,16),int),"targeted":np.zeros((16,N,1,16),int)}
    utility={}
    # Separate plans for every outer rotation, including its unseen calibration panels.
    all_plans=[]
    for fold in range(4):
        _,dev,cal,test=split(fold)
        table=pair_value(fusion[fold,dev])
        seq=sequence(fusion[fold,dev],order[dev])
        temps=[temperature(sum_scores(seq,2*i)) for i in range(1,17)]
        utility[fold]=dict(values=table.tolist(),routing_temperatures=temps)
        plan={k:v.copy() for k,v in plans.items()}
        fixed=route(table,None,temps,False)
        for p in cal+test:
            for m in range(N):
                def reveal(item):
                    k,r=divmod(item,2)
                    return fusion[fold,p,m,k,r].sum(axis=0)
                plan["targeted"][p,m,0]=route(table,reveal,temps,True)
                plan["fixed"][p,m,0]=fixed
        all_plans.append(plan)
    return all_plans,utility


def roll(x,plans,policy):
    """Fit final temperature on separate calibration episodes per prefix length."""
    out={n:[] for n in BUDGETS}
    temps={n:[] for n in BUDGETS}
    for f in range(4):
        _,_,cal,test=split(f)
        seq=sequence(x[f],plans[f][policy])
        for n in BUDGETS:
            # At terminal budget always use canonical ordering to avoid rounding artifacts.
            if n==32:
                raw=np.repeat(x[f].sum(axis=(2,3,4))[:,:,None,:],seq.shape[2],axis=2)
                if not np.allclose(sum_scores(seq[test],n),raw[test],atol=1e-9):
                    raise ValueError("terminal drift")
            else:
                raw=sum_scores(seq,n)
            temp=temperature(raw[cal])
            temps[n].append(temp)
            out[n].append(raw[test]/temp)
    return {n:np.concatenate(v) for n,v in out.items()},temps


def hard_stop(pair_cost,cap):
    if np.max(pair_cost)>C["pair_reserve"]:
        raise ValueError("pair reserve breached")
    prior=pair_cost.cumsum(axis=-1)-pair_cost
    return prior+C["pair_reserve"]<=cap
