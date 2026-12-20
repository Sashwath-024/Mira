"""Reproduce the word-only desktop control on the exposed challenge."""
from .lab import Word
from .data import rows,ROOT,file,save,ensure


def main():
    model=Word()
    answers=[r for r in rows() if r[0]=="mer"]
    results=[(model.compare(r[7]),r[5],len(r[7].strip())>20) for r in answers]
    out=dict(total=len(results),forced=sum(j==y for (j,ok),y,visible in results),
             displayed=sum(visible and ok for (j,ok),y,visible in results),
             right=sum(visible and ok and j==y for (j,ok),y,visible in results))
    dst=ROOT/"reports/diverse-word.json"
    if dst.exists():
        ensure(file(dst)==out,"word drift")
    else:
        save(dst,out)
    print(out)


if __name__=="__main__":
    main()
