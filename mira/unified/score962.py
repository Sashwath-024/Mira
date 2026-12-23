"""Score study 962. Choices use calibration rows only."""
import json,sys
from collections import Counter
import numpy as np
from . import bank962,train962 as t,roster962 as ro
from .train962 import K,FAM,old,r,q,sol958,net,ev,ex,ROOT,target
REPORT=ROOT/"reports/score962.json"

def fuse(lp,mode):
    """Average log probabilities, then renormalise."""
    z={"linear":lp[0],"network":lp[1:].mean(0),"both":.5*lp[0]+.5*lp[1:].mean(0)}[mode]
    return z-np.logaddexp.reduce(z,1,keepdims=True)

def unknown(z):
    """Higher means more likely a listed model."""
    top=z[:,:K].max(1)
    return {"none class":-z[:,K],"max probability":top-np.logaddexp.reduce(z[:,:K],1),"top versus none":top-z[:,K]}

def retain(scores,rate=.9):
    v=np.concatenate(scores);w=np.concatenate([np.full(len(a),1/len(a)) for a in scores]);o=np.argsort(v)
    return float(v[o][np.searchsorted(np.cumsum(w[o])/w.sum(),1-rate)])

def frozen(x):
    """954 and 960 exact predictions in the 32-label numbering."""
    a,b=old.reference();m=r.load(old.ART,old.REPORT);c=r.file(old.REPORT)["calibration"]["factors"]
    z=net.predict(x,b)[0]["neural"].astype(float);first=z.argmax(1)
    for f,e in zip(c,old.evidence(net.scale(x,a),m)):z[:,m["classes"]]+=e*f/2
    m=np.array([ro.KNOWN.index(k) for k in net.TARGETS])
    return m[first],m[z.argmax(1)]

def interval(hit,group,n=1000):
    keys,g=np.unique(group,return_inverse=True);a=np.bincount(g,hit);b=np.bincount(g)
    ix=np.random.default_rng(962).integers(len(keys),size=(n,len(keys)))
    return np.quantile(a[ix].sum(1)/b[ix].sum(1),[.025,.975]).round(4).tolist()

def main():
    models,mean,sd=t.models()
    ids,keep,x=bank962.read()
    known=ids[:,0]=="known"
    def rows(mask):
        ix=np.flatnonzero(mask&keep);return ids[ix],np.asarray(x[ix],np.float32)
    parts=r.inputs();old_ids={}
    sets={"cal":rows(known&(ids[:,1]=="cal")),"cal none":rows(ids[:,0]=="neg_cal"),
          "team cal":parts["team_cal"],"pi cal":(parts["developer"][0],parts["developer"][1])}
    P={k:t.predict(models,v[1],mean,sd) for k,v in sets.items()}
    Y={k:np.array([target(m) for m in v[0][:,4]]) for k,v in sets.items()}
    def group(k):
        h=np.array([str(m).startswith(t.HELD) for m in sets[k][0][:,4]]);return Y[k]<K,(Y[k]==K)&~h
    choice={}
    for mode in ("linear","network","both"):
        Z={k:fuse(p,mode) for k,p in P.items()}
        acc=[float((Z[k][:,:K].argmax(1)==Y[k])[Y[k]<K].mean()) for k in ("cal","team cal")]
        for name in unknown(Z["cal"]):
            s={k:unknown(z)[name] for k,z in Z.items()}
            # Keep 90% of known calibration replies overall, each source weighted equally, as locked.
            cut=retain([s[k][group(k)[0]] for k in ("cal","team cal")])
            fa=float((s["cal none"]>=cut).mean())
            choice[mode,name]=(np.mean(acc),-fa,float(cut),acc)
            print(mode,name,"cal exact",np.round(acc,3),"cal false accept",round(fa,3))
    mode=max(("linear","network","both"),key=lambda m:choice[m,"none class"][0])
    name=max(("none class","max probability","top versus none"),key=lambda s:choice[mode,s][1])
    cut=choice[mode,name][2];print("chosen",mode,name,cut,flush=True)
    tests={"SpeechMap whole":rows(known&(ids[:,1]=="test")&(ids[:,3]=="whole")),"SpeechMap passages":rows(known&(ids[:,1]=="test")&(ids[:,3]=="part")),
           "New families":rows((ids[:,0]=="family")&(ids[:,3]=="whole")),"New siblings":rows((ids[:,0]=="sibling")&(ids[:,3]=="whole"))}
    for k in ("team_test","external","benchmark","forms"):tests[k]=parts[k]
    for k,b in (("AgentLogs",q.p),("research",q.prior),("neon and controls",q),("sol",sol958)):
        a=r.load(b.ART,b.REPORT);tests[k]=a["ids"],a["x"]
    out=dict(chosen=[mode,name,cut],calibration={" / ".join(k):v for k,v in choice.items()},tests={})
    lines=[]
    for k,(rid,rx) in tests.items():
        rx=np.asarray(rx,np.float32);y=np.array([target(m) for m in rid[:,4]]);kn=y<K
        z=fuse(t.predict(models,rx,mean,sd),mode);guess=z[:,:K].argmax(1);ok=unknown(z)[name]>=cut
        hit=(guess==y)&kn;row=dict(known=int(kn.sum()),outside=int((~kn).sum()))
        if kn.any():
            before=np.isin(y,[ro.KNOWN.index(m) for m in net.TARGETS])
            a,b=frozen(rx[before]) if before.any() else (np.array([]),)*2
            g=rid[kn,7 if k=="team_test" else 2]
            row.update(correct=int(hit.sum()),interval=interval(hit[kn].astype(float),g),family=int((FAM[guess]==FAM[y])[kn].sum()),
                kept=int((ok&kn).sum()),kept_correct=int((ok&hit).sum()),shared=int(before.sum()),shared_correct=int(hit[before].sum()),
                shared_954=int((a==y[before]).sum()),shared_960=int((b==y[before]).sum()),
                by={ro.KNOWN[j]:[int(hit[y==j].sum()),int((y==j).sum()),Counter(ro.KNOWN[i] for i in guess[y==j]).most_common(2)] for j in sorted(set(y[kn]))})
        if (~kn).any():row.update(accepted=int((ok&~kn).sum()),accepted_by={str(m):[int(ok[rid[:,4]==m].sum()),int((rid[:,4]==m).sum())] for m in sorted(set(rid[~kn,4]))})
        out["tests"][k]=row
        print(k,{a:b for a,b in row.items() if a not in ("by","accepted_by")},flush=True)
    if "--save" in sys.argv:REPORT.write_text(json.dumps(out,indent=1),encoding="utf-8",newline="\n")
    return out
if __name__=="__main__":main()
