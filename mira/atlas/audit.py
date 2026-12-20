"""Reopen pinned inputs and audit exact capped-token leakage across partitions."""
from collections import Counter,defaultdict
from .data import read,rows,ROOT,file,save,ensure,h,norm


def main():
    grid,_,models=read()
    idx={(s,h(k)):v for (s,d,k),v in grid.items()}
    del grid
    data=rows()
    groups=defaultdict(list)
    for s,d,k,role,j,text,seq,span in data:
        if s!="stress":
            from .data import LABELS
            ref=idx["val" if s in ("cal","fusion") else s,k]
            ensure(text==ref[role,LABELS[j]],"label drift")
        groups[s].append((k,tuple(seq),norm(text)))
    result={}
    for s in ("train","fusion","cal"):
        seen=[{v[i] for v in groups[s]} for i in range(3)]
        for name,group in groups.items():
            if name!=s:
                counts=[sum(v[i] in seen[i] for v in group) for i in range(3)]
                result[s+"/"+name]=counts
    out=ROOT/"reports/atlas-overlap.json"
    if out.exists():
        ensure(file(out)==result,"overlap drift")
    else:
        save(out,result)
    print("cross-overs (seeds, token spans, full texts)",{k:v for k,v in result.items() if any(v)})


if __name__=="__main__":
    main()
