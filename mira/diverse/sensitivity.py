"""Descriptive duplicate sensitivity. Never fit or change decisions."""
from collections import Counter,defaultdict
from .data import rows,tokenizer,CAP,norm,h,digest,ensure,file,save,ROOT
from .fusion import RESULT,np,folder
import itertools


def main():
    report=file(RESULT)
    run=folder(report["run"])
    path=run/"decisions.npz"
    ensure(digest(path)==report["hashes"]["decisions.npz"],"archive")
    with np.load(path,allow_pickle=False) as a:
        decisions={k:a[k].argmax(1) for k in ("prior","combined")}
    tr=set()
    spans=set()
    tok=tokenizer()
    data=[]
    it=rows()
    while block:=list(itertools.islice(it,400)):
        for r,c in zip(block,tok.encode_batch([r[7] for r in block],add_special_tokens=False),strict=True):
            if r[0]=="train":
                tr.add(h(norm(r[7])))
                spans.add(h(str(c.ids[:CAP])))
            else:
                data.append(r)
    out={}
    for key in report["groups"]:
        cases=defaultdict(Counter)
        groups=defaultdict(list)
        for i,r in enumerate(data):
            if r[0]!=key or r[5]>=5:
                continue
            valid=bool(r[8])
            if valid:
                cases[r[7]][r[5]]+=1
            match=h(norm(r[7])) in tr or h(str(r[8])) in spans
            for g in ("overlap" if match else "unmatched","short" if len(r[7].split())<20 else "longer"):
                groups[g].append((i,r[5],valid))
        out[key]=dict(max_correct=sum(max(c.values()) for c in cases.values()),
                      cross_family_strings=sum(len(c)>1 for c in cases.values()))
        for g,ix in groups.items():
            out[key][g]=dict(n=len(ix),**{m:sum(int(valid and v[i]==y) for i,y,valid in ix) for m,v in decisions.items()})
    dst=ROOT/"reports/diverse-sensitivity.json"
    if dst.exists():
        ensure(file(dst)==out,"drift")
    else:
        save(dst,out)
    print(out)


if __name__=="__main__":
    main()
