from concurrent.futures import ThreadPoolExecutor
from mira.pilot6.collect import ROOT,ensure,runtime,invoke,valid,file,save,direct,digest,lock
from mira.pilot6.tasks import BLIND
from pathlib import Path

HERE=Path(__file__).parent
OUT=ROOT/"data/pilot7-repair"


def query(i,changed):
    a=i//4+12
    text=[f"Write Python def solve(xs) to count values below {a}. Python only, maximum three lines.",
          f"Sort [{a},0,3,-5,1] ascending. Output the corrected list only.",
          f"Give a JSON object with key total and integer value {a}. JSON only.",
          f"There are {a} pins. Four roll away and one returns. How many remain? One integer."][i%4]
    if changed:
        return [dict(role="user",content=BLIND+"\n\n"+text)],768
    return [dict(role="system",content=BLIND),dict(role="user",content=text)],512


def main():
    direct(OUT).mkdir(exist_ok=True)
    save(OUT/"lock.json",lock([HERE/"repair.py",ROOT/"research/pilot7-repair.md"]))
    if not direct(OUT/"attempts.json").exists():
        with runtime(11) as (call,props),ThreadPoolExecutor(8) as pool:
            def generate(j):
                i,c=divmod(j,2)
                chat,cap=query(i,c)
                return invoke(call,chat,719000+i,.7,cap)
            save(OUT/"attempts.json",list(pool.map(generate,range(64))))
    rows=file(OUT/"attempts.json")
    ensure(len(rows)==64,"count")
    stats={}
    for c,mode in enumerate(("previous","single")):
        ok=[]
        for i,r in enumerate(rows[c::2]):
            chat,cap=query(i,c)
            ok.append(valid(r,chat,719000+i,.7,cap))
        stats[mode]=dict(valid=sum(ok),slots=32,over512=sum(r["output"]>512 for r in rows[c::2]),
                     tokens=sum(r["input"]+r["output"] for r in rows[c::2]))
    stats.update(passed=stats["single"]["valid"]>=31,identical_renderings=sum(a["rendered"]==b["rendered"] for a,b in zip(rows[::2],rows[1::2])),
                 sha256=digest(OUT/"attempts.json"))
    save(ROOT/"reports/pilot7-repair.json",stats)
    print(stats)


if __name__=="__main__":
    main()
