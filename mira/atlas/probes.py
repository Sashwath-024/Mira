"""Optional research prompts. No network or automatic submissions."""
import itertools
import numpy as np

GENRES={
    "academic":"Write the abstract of a fictional research paper. Describe the study design, findings and one limitation.",
    "comment":"Write a thoughtful reader comment on a town discussion board. Weigh the tradeoffs and offer a practical suggestion.",
    "news":"Write a short local news article. Lead with what changed, then explain the evidence and the remaining uncertainty.",
    "wiki":"Write a neutral encyclopedia entry on the pilot project. Explain its background, aims, outcomes and limitations."
}
SCENE=("In the fictional town of Elmford, three libraries began lending tools as well as books. "
       "During the six-month trial, 420 residents borrowed tools. Visits rose 14 percent compared with the prior six months. "
       "Two libraries also extended their opening hours. The town has no comparison group.")


def prompt(genre):
    return SCENE+" "+GENRES[genre]+" Use 140 to 180 words in English. Return only the requested text."


def policy(scores,s,d,y):
    names=sorted(GENRES)
    pairs=list(itertools.combinations(range(5),2))
    def rates(split):
        a=[]
        for i,j in pairs:
            row=[]
            for genre in names:
                ids=(s==split)&(d==genre)&np.isin(y,[i,j])
                gap=(scores[ids,i]-scores[ids,j])*np.where(y[ids]==i,1,-1)
                row.append(float(np.mean((gap>0)+.5*(gap==0))))
            a.append(row)
        return np.array(a)
    train=rates("fusion")
    choice=train.argmax(1)
    result={"default":names[train.mean(0).argmax()],"pairs":{f"{i}-{j}":names[k] for (i,j),k in zip(pairs,choice)}}
    test=rates("test")
    result["proxy"]=dict(selected=float(test[np.arange(len(pairs)),choice].mean()),
                         mean=float(test.mean()),news=float(test[:,names.index("news")].mean()))
    return result
