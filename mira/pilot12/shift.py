"""Frozen short-answer comparison across selected external conditions."""
from collections import Counter
import json,random,subprocess,hashlib,sys
import numpy as np
from threadpoolctl import threadpool_limits
from mira.pilot11.intake import HH,PINS,hashtext,LICENSE
from .evaluate import ROOT,file,save,digest,ensure,previous,model,utility,scores,compare,direct

PERSONAS=("ISTJ","ENFP","INTP","ESFJ")
DEST=ROOT/"data/pilot12-shift.json"
CHECK=ROOT/"reports/pilot12-shift-source.json"


def intake():
    prompts={}
    rows=[]
    system={}
    for i,(label,h) in enumerate(PINS.items()):
        url=HH+"data/exp_mbti_"+label+".json"
        b=subprocess.run(["curl.exe","-q","-fsSL","--proto","=https","--max-time","120","--retry","2",
            "--max-filesize","15000000",url],check=True,stdout=subprocess.PIPE).stdout
        ensure(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==h,"source")
        a=json.loads(b)["results_by_persona"]
        lookup={(r["scale"],str(r["item_id"])):hashtext(r["user_prompt"]) for r in a["Default"]["responses"]}
        for k,p in enumerate(PERSONAS):
            block=a[p]
            s=hashtext(block["persona_prompt"])
            ensure(system.setdefault(p,s)==s,"persona drift")
            for r in block["responses"]:
                key=lookup[r["scale"],str(r["item_id"])]
                prompt=hashtext(r["user_prompt"])
                ensure(prompts.setdefault((k,key),prompt)==prompt,"prompt drift")
                for v in r["samples"]:
                    t=v["raw_response"] or ""
                    ok=bool(t.strip()) and not v["request_error"] and not previous.HIDDEN.search(t)
                    rows.append([k,i,key,int(v["sample_index"]),previous.NAMES.sub("[redacted]",t) if ok else ""])
        print(label,len(rows),flush=True)
    ensure(len(rows)==35360 and len(prompts)==884,"grid")
    save(DEST,rows)
    save(CHECK,dict(personas=list(PERSONAS),sources=PINS,base=HH,license=LICENSE,system=system,
         credit="heihei, LLM Psychology Raw Experiment Data",changes="Only masked final answers and matched keys. No training.",
         records=len(rows),sha256=digest(DEST)))


def compute(x,m):
    panel=[]
    for block in x.reshape(-1,8,8,5):
        order=np.argsort([-utility(item[:6,:2]) for item in block],kind="stable")
        vals=[]
        for i in order[:2]:
            item=block[i]
            a=compare(item[:6,:2],item[:,2:].ravel(),dict(kind="generic",answer=None))
            vals.append(np.stack([scores(a,m),a["cosine"]*a["ok"]],-1))
        total=np.sum(vals,0).reshape(8,3,6,2)
        count=(block[order[:2],:,2:]!="").sum(0)
        panel.append((total,count))
    z,counts=map(np.stack,zip(*panel))
    perm=np.random.default_rng(previous.SEED).random((len(z),1,3,6)).argsort(-1)
    index=np.take_along_axis(z,perm[...,None],axis=3).argmax(3,keepdims=True)
    pred=np.take_along_axis(perm[...,None],index,axis=3).squeeze(3)
    pred=np.where(counts[...,None]>0,pred,-1)
    top=np.sort(z/counts.clip(min=1)[...,None,None],axis=3)
    peak=top[:,:,:,-1,:]
    score=np.stack([peak[...,0],peak[...,1],peak[...,1]-.5*top[:,:,:,-2,1]],-1)
    return pred,np.where(counts[...,None]>0,score,-np.inf)


def evaluate():
    ensure(digest(DEST)==file(CHECK)["sha256"],"data")
    data=file(DEST)
    default,c,_=previous.data("psych")
    keys=sorted({r[2] for r in data})
    random.Random(previous.SEED).shuffle(keys)
    idx={k:i for i,k in enumerate(keys)}
    shifted=np.full((4,221,8,5),None,object)
    for p,i,k,j,t in data:
        ensure(0<=j<5 and shifted[p,idx[k],i,j] is None,"duplicate")
        shifted[p,idx[k],i,j]=t
    ensure(all(isinstance(t,str) for t in shifted.flat),"missing")
    m=model()
    _,score=compute(default,m)
    known=score[:c,:6].reshape(-1,3)
    cut=np.sort(known,axis=0)[int(np.ceil(.1*len(known)))-1]
    ensure(np.isfinite(cut).all(),"calibration")
    out={}
    for k,name in enumerate(PERSONAS):
        for mode in ("matched","changed"):
            a=shifted[k,:216].copy()
            if mode=="changed":
                a[:,:,:2]=default[:,:,:2]
            pred,score=compute(a,m)
            row={}
            for j,method in enumerate(("verifier","cosine","contrast")):
                hit=pred[c:,:6,:,min(j,1)]==np.arange(6)[None,:,None]
                accept=score[c:,:6,:,j]>=cut[j]
                row[method]=dict(correct=int(hit.sum()),accepted=int(accept.sum()),correct_accept=int((hit&accept).sum()),
                    stress=(score[c:,6:,:,j]>=cut[j]).sum((0,2)).tolist())
            out[name+"-"+mode]=row
    return out


if __name__=="__main__":
    if "--intake" in sys.argv:
        intake()
    else:
        with threadpool_limits(limits=1):
            result=evaluate()
            ensure(result==evaluate(),"replay")
        save(ROOT/"reports/pilot12-shift.json",result)
        print("verified")
