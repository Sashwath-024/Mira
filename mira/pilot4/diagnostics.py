"""Descriptive diagnostics, never used for selection or tuning."""
from collections import Counter
import numpy as np
from scipy.special import softmax
from .tasks import KIND
from .assets import LABELS
from .stats import summary,pairs
from .route import BUDGETS
from .read import ensure


def profile(rows,keys,ids,native,utility):
    good=np.array([rows[key]["ok"] for key in keys])[ids]
    flags=np.array([rows[key]["flags"] for key in keys])[ids]
    texts=np.array([rows[key]["text"] for key in keys],dtype=object)[ids]
    result={}
    for k,name in enumerate(KIND):
        by_source={}
        for m,label in enumerate(LABELS):
            f=flags[:,m,k]
            ok=good[:,m,k]
            paired=ok.all(-1)
            a,b=f[paired][:,:,3].T
            t=texts[:,m,k]
            repeats=ok.all(1)
            rec=dict(available=ok.sum((0,1)).tolist(),both=int(paired.sum()),
                     flags_by_arm=(f*ok[...,None]).sum((0,1)).tolist(),
                     pass_to_fail=int((a>b).sum()),fail_to_pass=int((a<b).sum()),
                     equal_text=int((t[:,:,0]==t[:,:,1])[paired].sum()),
                     repeated=int(repeats.sum()),repeat_changed=int((t[:,0]!=t[:,1])[repeats].sum()))
            by_source[label]=rec
        x=native["fusion"][:,:,k].sum(3)
        pm=pairs(x)
        result[name]=dict(by_source=by_source,paired_accuracy=summary(x)["accuracy"],pairs=pm)
    leave={}
    for name in ("raw","format","normalized","fusion","behaviour"):
        x=native[name].sum((3,4))
        total=x.sum(2)
        leave[name]={q:summary((total-x[:,:,k])[:,:,None])["accuracy"] for k,q in enumerate(KIND)}
    utility_top={}
    for pair in pm:
        i,j=map(int,pair.split("-"))
        utility_top[pair]=[KIND[int(np.argmax(np.array(record["values"])[:,i,j]))] for record in utility.values()]
    # Post-hoc support sensitivity only. The common mask uses all deployments,
    # so this can never be an online policy or a training feature.
    mask=good.all(1,keepdims=True)
    sensitivity=dict(common_calls=int(mask.sum()),by_panel=mask.sum((1,2,3,4)).tolist(),methods={})
    for name in ("raw","format","normalized","fusion","behaviour","length"):
        x=(native[name]*mask[...,None]).sum((2,3,4))[:,:,None]
        sensitivity["methods"][name]=summary(x)
    # Native first prompts only. Confirm the actual visible wrapper equivalence classes.
    frames={}
    for m,label in enumerate(LABELS):
        signature=tuple(rows[keys[i]]["rendered"] for i in ids[:,m,: ,0,0].flat)
        frames.setdefault(signature,[]).append(label)
    return dict(common=sensitivity,types=result,omit=leave,development_top=utility_top,native_groups=list(frames.values()))


def traces(order,pred,cost):
    log=[]
    ambiguity={}
    for n in BUDGETS:
        counts=Counter()
        for p in range(16):
            for m in range(8):
                prob=softmax(pred[n][p,m,0])
                top=sorted(range(8),key=lambda j:-prob[j])
                item=int(order[p,m,0,n//2]) if n<32 else None
                next_kind=KIND[item//2] if item is not None else None
                counts["-".join(map(str,sorted(top[:2])))]+=1
                log.append(dict(panel=p,source=m,n=n,probabilities=prob.tolist(),leaders=top[:2],
                                next_if_continuing=next_kind,next_arm="B" if n==1 else "A" if n<32 else None,
                                tokens=int(cost[p,m,0,n-1,0]),attempts=int(cost[p,m,0,n-1,1])))
        ambiguity[n]=dict(counts.most_common())
    selected=correct=0
    for p in range(16):
        for m in range(8):
            seq=[r for r in log if r["panel"]==p and r["source"]==m]
            done=False
            last=None
            for r in seq:
                lead=r["leaders"][0]
                accept=r["n"]>=4 and lead==last and r["probabilities"][lead]>=.9
                r["action"]="offline replay" if done else "accept" if accept else "abstain" if r["n"]==32 else "continue"
                if accept and not done:
                    selected+=1
                    correct+=int(lead==m)
                    done=True
                last=lead
    ensure(len(log)==128*len(BUDGETS),"missing episode")
    return log,dict(top_pairs=ambiguity,selected=selected,correct=correct)
