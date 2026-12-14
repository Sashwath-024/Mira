"""Publish aggregate tables to the local research tree only."""
import argparse
import csv
import io
import json
import re
import numpy as np
from .collect import direct,ROOT,atomic_text,digest
from .read import ensure
from .route import BUDGETS,POLICIES
from .evaluate import evaluate


def chart(report):
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="625" viewBox="0 0 1080 625">',
         '<title>Eight-way identification by question order and budget</title>',
         '<rect width="1080" height="625" fill="#f8fafc"/>',
         '<g font-family="Segoe UI,Arial,sans-serif" fill="#142942">']
    def text(x,y,s,size=15,anchor="start",bold=400,color="#142942"):
        svg.append(f'<text x="{x}" y="{y}" fill="{color}" text-anchor="{anchor}" font-weight="{bold}" font-size="{size}">{s}</text>')
    def line(x,y,a,b,color="#d3dee7",width=1,dash=""):
        svg.append(f'<path d="M{x} {y} L{a} {b}" stroke="{color}" stroke-width="{width}" stroke-dasharray="{dash or "none"}"/>')
    text(46,43,"MIRA    /    PILOT 04      •      DEVELOPMENT",14,bold=700,color="#136a76")
    text(46,86,"Exact identification as evidence accumulates",32,bold=700)
    text(46,115,"Character and formatting scores   •   16 held panels   •   same 32 responses at the endpoint",17)
    colors=["#475cba","#bd5413","#007966"]
    for j,title in enumerate(["Random (20 orders)","Fixed","Candidate-specific"]):
        x=46+221*j
        line(x,151,x+26,151,colors[j],3)
        text(x+36,156,title,15,bold=600)
    for col,(title,pair) in enumerate([("All 8 deployments  ·  128 episodes",None),
                                      ("Qwen 0.5B siblings  ·  32 episodes","1-2")]):
        left=88+col*514
        text(left-20,205,title,19,bold=600)
        def x(n):
            return left+414*(n-1)/31
        def y(p):
            return 510-278*p
        for p in [0,.25,.5,.75,1]:
            line(left,y(p),left+414,y(p))
            text(left-10,y(p)+5,str(int(p*100))+"%",13,"end")
        line(left,y(.125),left+414,y(.125),"#768ba0",1,"5 5")
        for n in BUDGETS:
            text(x(n),532+(15 if n==2 else 0),n,13,"middle")
        text(left+207,570,"Response slots",15,"middle",600)
        for j,policy in enumerate(POLICIES):
            def value(n):
                row=report["policies"][policy]["methods"]["fusion"][str(n)]
                return row["accuracy"] if not pair else row["pairs"][pair]["eight_way"]
            points=" ".join(f"{x(n)},{y(value(n))}" for n in BUDGETS)
            svg.append(f'<polyline points="{points}" fill="none" stroke="{colors[j]}" stroke-width="2.8" stroke-linejoin="round"/>')
            for n in BUDGETS:
                svg.append(f'<circle cx="{x(n)}" cy="{y(value(n))}" r="{5-j}" fill="{colors[j]}"><title>{policy}, {n} slots, {value(n):.1%}</title></circle>')
    text(46,606,"Both panels use eight candidate labels. Dashed line shows uniform chance (12.5%). Replays share answers.",15)
    return "\n".join(svg+["</g></svg>"])


def export(a,b):
    ensure(a!=b,"two independent fits required")
    for folder in (a,b):
        evaluate(folder)
    def load(folder):
        return json.loads((folder/"report.json").read_text())
    report,other=map(load,(a,b))
    ensure(report["meta"]["hashes"]==other["meta"]["hashes"],"repeat artifact mismatch")
    ensure({k:v for k,v in report.items() if k!="meta"}=={k:v for k,v in other.items() if k!="meta"},"repeat metrics")
    for folder in (a,b):
        with np.load(folder/"replay.npz",allow_pickle=False) as z:
            for policy in POLICIES:
                for n in BUDGETS:
                    probs=z[f"{policy}-{n}"]
                    hit=(probs.argmax(-1)==np.arange(8)[None,:,None])
                    metric=report["policies"][policy]["methods"]["fusion"][str(n)]
                    ensure(np.allclose(hit.mean((1,2)),metric["panels"]),"replay mismatch")
    report["replication"]={p.name:digest(p/"report.json") for p in (a,b)}
    path=ROOT/"reports"
    atomic_text(path/"pilot4.json",json.dumps(report,indent=2))
    f=io.StringIO()
    writer=csv.writer(f,lineterminator="\n")
    writer.writerow(["policy","slots","method","exact","ci_low","ci_high","macro_f1","nll","ece","brier",
                     "mean_tokens","mean_physical","mean_valid","small_qwen_8way","large_qwen_8way","lfm_8way"])
    for name,p in report["policies"].items():
        for method,scores in p["methods"].items():
            for n,s in scores.items():
                c=p["costs"][n]
                writer.writerow([name,n,method,s["accuracy"],*s["ci"],s["macro_f1"],s["nll"],s["ece"],s["brier"],
                                 c["tokens"],c["physical"],c["valid_answers"],
                                 *(s.get("pairs",{}).get(q,{}).get("eight_way","") for q in ["1-2","5-6","3-4"])])
    atomic_text(path/"pilot4-curves.csv",f.getvalue())
    atomic_text(path/"pilot4-curves.svg",chart(report))
    print("Replicated",len(report["meta"]["hashes"]),"artifacts")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("runs",nargs=2)
    runs=parser.parse_args().runs
    ensure(all(re.fullmatch("p4-[0-9]+",n) for n in runs),"unexpected folder")
    export(*(direct(ROOT/"runs"/n) for n in runs))
