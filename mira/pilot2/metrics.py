"""Family-cluster descriptive uncertainty. All seeds and repeats stay inside families."""
from itertools import product
import numpy as np

from .collect import CFG, LABELS, PARENTS

FAMILIES = list(CFG["tasks"])


def interval(rows):
    counts = np.asarray(rows, dtype=float)
    rng = np.random.default_rng(CFG["seed"])
    selected = rng.integers(len(counts), size=(10000, len(counts)))
    draws = counts[selected].sum(axis=1)
    return np.quantile(draws[:,0]/draws[:,1], [.025,.975]).tolist()


def strata(items):
    buckets = {}
    for (model,parent,*_),pred in items.items():
        name = PARENTS[parent][0]
        buckets.setdefault(name, [0,0])
        buckets[name][0] += int(model==pred)
        buckets[name][1] += 1
    return buckets


def scores(preds):
    if not preds:
        return None
    matrix = np.zeros((len(LABELS),len(LABELS)),dtype=int)
    for key,pred in preds.items():
        matrix[LABELS.index(key[0]), LABELS.index(pred)] += 1
    actual=matrix.sum(1)
    correct=matrix.diagonal()
    by_family=strata(preds)
    qwen=matrix[1:3,:]
    return dict(n=len(preds),correct=int(correct.sum()),accuracy=float(correct.sum()/len(preds)),
                interval95=interval(list(by_family.values())),families=by_family,
                macro_f1=float(np.mean(2*correct/np.maximum(1,actual+matrix.sum(0)))),
                recall=[float(c/n) if n else None for c,n in zip(correct,actual)],
                confusion=matrix.tolist(),qwen_correct=int(correct[1:3].sum()),
                qwen_n=int(qwen.sum()),qwen_swaps=int(matrix[1,2]+matrix[2,1]))


def contrast(interactions, ordered):
    if interactions.keys()!=ordered.keys() or not ordered:
        raise ValueError("Unmatched decisions")
    a,b=strata(interactions),strata(ordered)
    diffs=np.array([[a[k][0]-b[k][0],a[k][1]] for k in a])
    num=int(diffs[:,0].sum())
    denom=int(diffs[:,1].sum())
    signs=np.array(list(product([-1,1],repeat=len(a))))
    flips=signs @ diffs[:,0]
    return dict(delta=num/denom,interval95=interval(diffs),
                two_sided_p=float(np.mean(abs(flips)>=abs(num))),
                correct_difference=num,matched_decisions=denom,
                family_correct_delta={k:int(d[0]) for k,d in zip(a,diffs)},
                omit_one_family=[float((num-x)/(denom-n)) for x,n in diffs if n<denom])
