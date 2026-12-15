"""Generate a linked aggregate report from a pair of verified local fits."""
import argparse,csv,io,json,re
from pathlib import Path
import numpy as np
from .collect import ROOT,direct,file,save,digest,ensure,atomic_text
from .evidence import LABELS,RECEIPT,LARGE
from .stats import BUDGETS,LEVELS

DIR=ROOT/"reports"
MODES=["base","tight","new"]
METHODS=["control","raw","normalized","processed","behaviour","joint","hard_family","hierarchy","specialist",
         "equal","selected","attention","contrastive","hybrid"]


def write(name,text):
    path=direct(DIR/name)
    if path.exists():
        ensure(path.read_text(encoding="utf8")==text,"export changed "+name)
    else:
        atomic_text(path,text)


def metric(r,e,k,n=8):
    return r["scenarios"][e][str(n)]["methods"][k]


def pct(x):
    return "—" if x is None else f"{100*x:.1f}"


def csv_text(r):
    f=io.StringIO()
    writer=csv.writer(f,lineterminator="\n")
    writer.writerow(["condition","slots","method","accuracy","macro_f1","family_accuracy","groups","episodes","temperature",
        "nll","ece","brier","mean_tokens","usable","no_evidence","coverage_at_90","selective_at_90",*r["labels"]])
    for e,budgets in r["scenarios"].items():
        for n,row in sorted(budgets.items(),key=lambda item:int(item[0])):
            cost=row["cost"]
            for name,s in row["methods"].items():
                a=s.get("selective",{}).get("0.9",{})
                writer.writerow([e,n,name,s["accuracy"],s["macro_f1"],s["family_accuracy"],cost["groups"],s["episodes"],
                    *[s.get(k) for k in ("temperature","nll","ece","brier")],cost["tokens"],cost["usable"],cost["empty"],
                    a.get("coverage"),a.get("accuracy"),*s["recall"]])
    return f.getvalue()


def tables(r):
    lines=["# Pilot 5 | Measurement tables",
        "All accuracy, coverage, recall, F1 and ECE figures are percentages. Three main conditions share 24 panels. Auxiliary conditions share four. [Main study](pilot5.md) · [Curves CSV](pilot5-curves.csv) · [Full metrics](pilot5.json)"]
    def table(cols,rows):
        lines.append("| "+" | ".join(cols)+" |\n|"+"---|"*len(cols)+"\n"+
                     "\n".join("| "+" | ".join(map(str,row))+" |" for row in rows))
    lines.append("## Eight responses per decision")
    lines.append("Base and tight are seen instructions. New uses an instruction excluded from training, development and calibration. Except for control, models train on base and tight. Hard routing only produces labels. Selected denotes the development decision and may repeat a baseline.")
    def listing():
        for method in METHODS:
            z=metric(r,"new",method)
            yield [method,*[pct(metric(r,e,method)["accuracy"]) for e in MODES],pct(z["macro_f1"]),
                   pct(z["family_accuracy"]),pct(z.get("ece")),round(z["nll"],3) if "nll" in z else "—"]
    table(["Method","Base","Tight","New","New F1","New family","New ECE","New NLL"],listing())
    lines.append("## Unseen instruction across budgets")
    table(["Slots","Groups","Episodes","Tokens","Usable",*["Control","Augmented","Joint","Attention","Hybrid"]],
        ([n,v["cost"]["groups"],v["methods"]["raw"]["episodes"],round(v["cost"]["tokens"]),round(v["cost"]["usable"],2),
          *[pct(v["methods"][k]["accuracy"]) for k in ["control","raw","joint","attention","hybrid"]]]
          for n,v in sorted(r["scenarios"]["new"].items(),key=lambda item:int(item[0]))))
    lines.append("Intervals are suppressed below twelve groups. A 64-slot estimate uses only three groups. The 24-slot partition differs from the prefixes used in 64-slot stopping.")
    lines.append("## Exact recall per deployment, unseen instruction at eight slots")
    names=["control","raw","joint","hard_family","specialist","attention","hybrid"]
    table(["Deployment",*names],([name,*[pct(metric(r,"new",k)["recall"][i]) for k in names]] for i,name in enumerate(r["labels"])))
    lines.append("## Fine discrimination")
    lines.append("The first value is exact eight-way recall for these sources. The second restricts the same scores to the named candidate subset. Pair membership is privileged information.")
    def pairs():
        for pair in ("1-6","1-2","5-6","3-4","1-2-5-6"):
            label=" + ".join(LABELS[int(i)] for i in pair.split("-"))
            row=[label]
            for method in ("raw","hierarchy","specialist","joint","contrastive","hybrid"):
                v=metric(r,"new",method)["pairs"][pair]
                row.append(pct(v["exact"])+" / "+pct(v["restricted"]))
            yield row
    table(["Candidates","Augmented","Soft family","Specialist","Joint","Contrastive","Hybrid"],pairs())
    lines.append("## Verifiable behaviour, unseen instruction")
    lines.append("Counts over 24 prompts per task and deployment. Denominators are usable answers. Code measures parsed solve(xs) signature, line limit and absence of a fence. Constraint measures the six-word form. Neither measures semantic correctness. All other columns count exact parsed keys.")
    kinds=["code","math","json","logic","debug","constraint","edge","priority"]
    def profile():
        for m,v in r["profiles"]["new"].items():
            yield [m,*[str(v[k]["indicators"][2 if k in ("code","constraint") else 1])+"/"+str(v[k]["valid"]) for k in kinds]]
    table(["Deployment",*kinds],profile())
    lines.append("## Confidence and coverage, unseen instruction")
    table(["Method","Cutoff","Accepted","Coverage","Correct among accepted","Selective accuracy"],
        ([k,t,v["accepted"],pct(v["coverage"]),v["correct"],pct(v["accuracy"])] for k in ("control","raw","joint","attention","hybrid")
         for t,v in metric(r,"new",k)["selective"].items()))
    lines.append("Sequential decisions require the same leader at two successive checkpoints and at least .90 confidence at the later checkpoint, starting at four slots.")
    table(["Method","Limit","Accepted","Coverage","Selective accuracy","Mean slots"],
        ([k,n,v["accepted"],pct(v["coverage"]),pct(v["accuracy"]),round(v["mean_slots"],2)]
          for k,res in r["stopping"]["new"].items() for n,v in sorted(res.items(),key=lambda item:int(item[0]))))
    lines.append("## Paired auxiliary shifts")
    lines.append("Four matched panels, 32 episodes per condition. Each row compares exactly those panels with base. Agent simulates a worker message. Cool changes temperature alone. Fold retains native turn delimiters and places system text inside the user message.")
    table(["Change","Method","Matched base","Changed"],([mode,k,pct(v["base"]["accuracy"]),pct(v["other"]["accuracy"])]
        for mode,methods in r["paired_aux"].items() for k,v in methods.items()))
    lines.append("## Unknowns, eight slots")
    lines.append("AUROC uses higher maximum probability to indicate known. False accepts use the same .90 threshold as known coverage. Liquid was withheld as a family from a six-class refit. Coder7B was withheld from the eight-class detector.")
    table(["Omitted","Instruction","AUROC","Unknown episodes","False accepts %","Known coverage","Known selective accuracy"],
          ([label,e,round(v["auroc"],3),v["unknown_count"],pct(v["false_accept"]),pct(v["known"]["coverage"]),pct(v["known"]["accuracy"])]
            for label,z in [("Liquid",r["family_omission"]["scenarios"]),("Coder7B",{e:j["8"]["raw"] for e,j in r["large"]["conditions"].items()})]
            for e,v in z.items()))
    return "\n\n".join(lines)+"\n"


def chart(r):
    out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 610" width="1080" height="610">',
        '<title>Transfer under matched training budgets, eight-way top-1</title>',
        '<rect width="1080" height="610" fill="#f8fafb"/><g font-family="Segoe UI,Arial,sans-serif" fill="#163045">']
    def text(x,y,value,size=15,weight=400,anchor="start"):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{value}</text>')
    def line(a,b,c,d,color="#d7e0e9",width=1):
        out.append(f'<path d="M{a} {b} L{c} {d}" stroke="{color}" stroke-width="{width}"/>')
    text(40,42,"MIRA   /   05     •     HELD COMPOSITIONS",15,700)
    text(40,87,"Can the detector transfer to a new instruction?",32,700)
    text(40,120,"Exact deployment accuracy    ·    8 candidates    ·    equal training slots    ·    12.5% uniform chance",17)
    for i,(c,label) in enumerate([("#525e9b","Neutral repeats"),("#008278","Instruction augmentation")]):
        line(40+i*210,155,72+i*210,155,c,4)
        text(82+i*210,160,label,16,600)
    for i,(e,title) in enumerate(zip(MODES,["Base instruction","Terse instruction","Unseen instruction"])):
        left=78+337*i
        text(left-12,212,title,19,600)
        for y in (0,25,50,75,100):
            pos=478-y*2.38
            line(left,pos,left+272,pos)
            text(left-9,pos+4,str(y)+"%",12,400,"end")
        for j,n in enumerate(BUDGETS):
            text(left+j*38.8,503,n,14,400,"middle")
        for method,c in (("control","#525e9b"),("raw","#008278")):
            pts=[(left+j*38.8,478-238*metric(r,e,method,n)["accuracy"]) for j,n in enumerate(BUDGETS)]
            for (x,y),(u,v) in zip(pts,pts[1:]):
                line(x,y,u,v,c,3)
            for j,(x,y) in enumerate(pts):
                title=pct(metric(r,e,method,BUDGETS[j])["accuracy"])
                out.append(f'<circle cx="{x}" cy="{y}" r="4" fill="{c}"><title>{title}%</title></circle>')
    text(540,543,"Scheduled responses per episode   ·   discrete budgets",16,600,"middle")
    text(40,583,"24 panels at eight slots. Longer budgets pool disjoint panels, leaving only three groups at 64. Descriptive beyond the primary endpoint.",14)
    return "\n".join(out+["</g></svg>"])


def run(names):
    ensure(len(set(names))==2 and all(re.fullmatch("p5-[0-9]+",n) for n in names),"two distinct runs")
    folders=[direct(ROOT/"runs"/n) for n in names]
    a,b=[file(p/"results.json") for p in folders]
    ensure(a==b,"repeat drift")
    for p in folders:
        ensure(file(p/"training.json")["status"]=="complete","incomplete")
        for name,h in a["hashes"].items():
            ensure(re.fullmatch("[A-Za-z0-9.-]+",name) and digest(p/name)==h,"artifact mismatch")
        with np.load(p/"decisions.npz",allow_pickle=False) as v:
            for mode,curves in a["scenarios"].items():
                for n,row in curves.items():
                    for method,s in row["methods"].items():
                        z=v[f"{mode}-{n}-{method}"]
                        hit=z.argmax(-1)==np.arange(8)
                        ensure(hit.mean()==s["accuracy"] and np.allclose(hit.mean(1),s["panels"]),"score mismatch")
    unknown=file(folders[0]/"unknown.json")
    ensure(unknown==file(folders[1]/"unknown.json") and unknown["dataset"]==file(LARGE)["sha256"],"unknown drift")
    ensure(a["dataset"]==file(RECEIPT)["sha256"],"known receipt")
    a.update(large=unknown,runs={p.name:file(p/"training.json") for p in folders})
    save(DIR/"pilot5.json",a)
    write("pilot5-tables.md",tables(a))
    write("pilot5-curves.csv",csv_text(a))
    write("pilot5-curves.svg",chart(a))
    print("All replays matched",a["hashes"]["decisions.npz"])


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("runs",nargs=2)
    run(parser.parse_args().runs)
