"""Aggregate only. No free-form generations or private response features."""
from io import StringIO
import csv
from .collect import ROOT,direct,ensure,file
from .evaluate import REPORT,BUDGETS,POLICIES
from .tasks import KINDS

COLORS=["#454e63","#08766b","#2a5ec0","#af3c36","#8043a1"]


def write(name,text):
    p=direct(ROOT/"reports"/("pilot7-"+name))
    if p.exists():
        ensure(p.read_text(encoding="utf8")==text,"changed export")
    else:
        p.write_text(text,encoding="utf8",newline="\n")


def pct(x):
    return "—" if x is None else f"{100*x:.1f}"


def chart(s):
    lines=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1040 490" role="img">',
           '<title>Known identification and unknown false acceptance by question budget</title>',
           '<rect width="1040" height="490" fill="#fcfcfa"/>',
           '<g font-family="Segoe UI, sans-serif" fill="#182234" font-size="15">']
    def text(x,y,s,size=15):
        lines.append(f'<text x="{x}" y="{y}" font-size="{size}">{s}</text>')
    text(35,40,"MIRA    /    Pilot 7     •     Performance by interaction budget",24)
    for j,label in enumerate(("Known exact top-one  ↑","Unknown false acceptance  ↓")):
        l=85+500*j
        text(l,89,label,19)
        for tick in range(0,101,20):
            y=350-tick*2.35
            text(l-51,y+5,f"{tick}%")
            lines.append(f'<path d="M{l} {y}h378" stroke="#d8dbe1"/>')
        for i,n in enumerate((4,6,8,10)):
            text(l+i*126-6,375,str(n))
        for name,color in zip(POLICIES,COLORS):
            points=[]
            for i,n in enumerate((4,6,8,10)):
                row=s[str(n)][name]
                v=row["accuracy"] if j==0 else row["rules"]["pooled"]["fa"]
                x,y=l+i*126,350-235*v
                points.append(f"{x},{y}")
                lines.append(f'<circle cx="{x}" cy="{y}" r="4" fill="{color}"/>')
            xy=" ".join(points)
            lines.append(f'<polyline points="{xy}" stroke="{color}" stroke-width="2.5" fill="none"/>')
    for i,(name,color) in enumerate(zip(POLICIES,COLORS)):
        x=72+i*190
        lines.append(f'<path d="M{x} 411h32" stroke="{color}" stroke-width="4"/>')
        text(x+42,416,name)
    text(35,461,"56 shared panels    •    560 known and 168 unknown episodes    •    Pooled detector recalibrated for each order and budget")
    write("curves.svg","\n".join(lines+["</g></svg>",""]))


def main():
    r=file(REPORT)
    s=r["scenarios"]
    chart(s)
    buf=StringIO()
    w=csv.writer(buf,lineterminator="\n")
    w.writerow(["budget","order","detector","accuracy","family","tokens","slots","valid","calibration_coverage",
                "coverage","selective_accuracy","correct_accept","false_accept",*["FA_count_"+k for k in r["unknown"]],
                *["AUROC_"+k for k in r["unknown"]],*["coverage_"+k for k in r["known"]],*["recall_"+k for k in r["known"]]])
    lines=["# Pilot 7 tables","", "All rates in percent. Unknown entries are accepted counts out of 56 each in order "+
        ", ".join(r["unknown"])+". Each order has 560 known episodes. Coverage and selective accuracy refer to knowns. Correct accepts use all knowns as denominator. Tokens include input and output. See [all detectors](pilot7-metrics.csv) for calibration coverage, rankings and source breakdowns.",""]
    for n in BUDGETS:
        group=s[str(n)]
        lines.extend([f"## {n} "+("slots" if n<=10 else "token ceiling"),"",
            "Pooled detector. Recoveries and regressions are changes in raw correctness against the shared shuffled order.","",
            "| Order | Slots | Tokens | Top 1 | Family | Worst recall | Recovered / lost | Coverage | Selective | Correct accepts | FA | Accepted by unknown |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"])
        for policy in POLICIES:
            a=group[policy]
            b=a["rules"]["pooled"]
            k=b["known"]
            v=a["vs"]["fixed"]
            lines.append(f"| {policy} | {a['slots']:.2f} | {a['tokens']:.1f} | {pct(a['accuracy'])} | {pct(a['family'])} | {pct(a['worst'])} | {v['recovered']} / {v['regressed']} | {pct(k['coverage'])} | {pct(k['accuracy'])} | {pct(b['correct_accept'])} | {pct(b['fa'])} | {b['accepted']} |")
            for name,b in a["rules"].items():
                k=b["known"]
                w.writerow([n,policy,name,a["accuracy"],a["family"],a["tokens"],a["slots"],a["valid"],
                    b["calibration_coverage"],k["coverage"],k["accuracy"],b["correct_accept"],b["fa"],*b["accepted"],
                    *b["auroc"],*k["by_source"],*a["recall"]])
        lines.append("")
    lines.extend(["## Six fixed questions","","| Rejection score | Calibration | Coverage | Selective | Correct accepts | FA | Accepted by unknown | AUROC percentages |",
                  "|---|---:|---:|---:|---:|---:|---|---|"])
    for name,b in s["6"]["fixed"]["rules"].items():
        k=b["known"]
        auc=" / ".join(map(pct,b["auroc"]))
        lines.append(f"| {name} | {pct(b['calibration_coverage'])} | {pct(k['coverage'])} | {pct(k['accuracy'])} | {pct(b['correct_accept'])} | {pct(b['fa'])} | {b['accepted']} | {auc} |")
    for title,items,key,fmt in (("Six-slot recall",r["known"],"recall",pct),
                                ("Six-slot question use over 560 known episodes",KINDS,"selection",str)):
        lines.extend(["","## "+title,"","| Item | "+" | ".join(POLICIES)+" |","|---|"+"---:|"*5])
        for i,item in enumerate(items):
            lines.append("| "+item+" | "+" | ".join(fmt(s["6"][p][key][i]) for p in POLICIES)+" |")
    write("metrics.csv",buf.getvalue())
    write("tables.md","\n".join(lines)+"\n")


if __name__=="__main__":
    main()
