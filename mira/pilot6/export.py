"""Aggregate report and independent replay of private decisions. No raw answers in reports."""
import argparse,csv,io,re
import numpy as np
from .collect import ROOT,save,direct,digest,file,ensure,LABELS
from .data import REPORT
from .evaluate import METHODS,MODES
from .stats import primary

DIR=ROOT/"reports"


def write(name,text):
    dest=direct(DIR/name)
    if dest.exists():
        ensure(dest.read_text(encoding="utf8")==text,"changed export")
    else:
        with dest.open("x",encoding="utf8",newline="") as f:
            f.write(text)


def pct(x):
    return "—" if x is None else f"{100*x:.1f}"


def get(r,e,k,n=8):
    return r["scenarios"][e][str(n)]["methods"][k]


def strategy(k):
    if k=="selected_raw" or k.startswith("challenge"):
        return "challenge"
    return k if k in ("adaptive","global") else "fixed"


def export_csv(r):
    f=io.StringIO()
    w=csv.writer(f,lineterminator="\n")
    w.writerow(["environment","slots","method","episodes","exact","macro_f1","worst","family","ece",
                "tokens","valid","coverage90","selective90","wrong90",*LABELS[:10]])
    for e in MODES:
        for n,v in sorted(r["scenarios"][e].items(),key=lambda kv:int(kv[0])):
            for k,z in v["methods"].items():
                if "recall" not in z:
                    continue
                c=v["costs"][strategy(k)]
                a=z["selective"]["0.9"]
                w.writerow([e,n,k,z["episodes"],z["accuracy"],z["macro_f1"],z["worst"],z["family"],z["ece"],
                            c["tokens"],c["valid"],a["coverage"],a["accuracy"],a["wrong"],*z["recall"]])
    return f.getvalue()


def tables(r):
    lines=["# Pilot 6 | Comparison tables",
        "Percentages except counts, token use, NLL, and AUROC. All exact scores force one of ten labels. Missing evidence retains the decision in the denominator. [Study](pilot6.md) · [CSV](pilot6-curves.csv) · [Full metrics](pilot6.json)"]
    def table(cols,rows):
        lines.append("| "+" | ".join(cols)+" |\n|"+"---|"*len(cols)+"\n"+
                     "\n".join("| "+" | ".join(map(str,row))+" |" for row in rows))
    lines.append("## Blind system at eight responses")
    lines.append("Challenge uses both question choice and reconsideration. Weighted changes only scoring. Selected_raw uses only the chosen order. Global uses uniform utility. Adaptive uses posterior pair weights. Neural means average three seeds.")
    def comparisons():
        for k in METHODS:
            z=get(r,"blind",k)
            c=r["scenarios"]["blind"]["8"]["costs"][strategy(k)]
            yield [k,pct(z["accuracy"]),pct(z["macro_f1"]),pct(z["family"]),pct(z["worst"]),
                   pct(z["recall"][1]),pct(z["precision"][1]) if z["predicted"][1] else "—",
                   pct(z["ece"]),round(z["nll"],3),round(c["tokens"]),round(c["valid"],2)]
    table(["Method","Exact","F1","Family","Worst model","Qwen500 recall","Qwen500 precision","ECE","NLL","Tokens","Valid"],comparisons())
    lines.append("## Exact recall by model")
    methods=["fixed","challenge","weighted","selected_raw","attention","contrastive","bge","hybrid"]
    table(["Deployment",*methods],([name,*[pct(get(r,"blind",k)["recall"][m]) for k in methods]] for m,name in enumerate(LABELS[:10])))
    lines.append("## Within-family discrimination")
    lines.append("Eight answers, blind instruction. Each pair contributes 80 decisions. Restricted means the true pair was supplied to the same fitted classifier.")
    table(["Method","Pair","Exact","Swaps","Restricted"],([k," + ".join(LABELS[int(i)] for i in pair.split("-")),pct(v["exact"]),v["swaps"],pct(v["restricted"])]
        for k in ("fixed","challenge","attention","hybrid") for pair,v in get(r,"blind",k)["pairs"].items()))
    lines.append("## Conditions and matched comparisons")
    lines.append("Blind uses all 40 panels. Base and old use eight, folded, cool and language use four. The minimum across columns mixes panel subsets. Matched base scores below isolate each auxiliary change.")
    table(["Method",*MODES,"Lowest"],([k,*[pct(get(r,e,k)["accuracy"]) for e in MODES],
        pct(min(get(r,e,k)["accuracy"] for e in MODES))] for k in METHODS))
    table(["Method","Change","Reference","Matched reference","Changed"],([k,e,v["reference"],pct(v["accuracy"][k]),pct(get(r,e,k)["accuracy"])]
        for k in ("fixed","challenge","attention","hybrid") for e,v in r["matched"].items()))
    lines.append("## Budget curves on the blind system")
    lines.append("Each longer decision averages disjoint eight-answer blocks. Different horizons reuse answers. Only five groups remain at 64.")
    table(["Slots","Episodes",*methods],([n,get(r,"blind","fixed",n)["episodes"],*[pct(get(r,"blind",k,n)["accuracy"]) for k in methods]]
        for n in (4,8,16,32,64)))
    lines.append("## Coverage, errors and abstention")
    table(["Method","Threshold","Accepted","Coverage","Selective accuracy","Incorrect accepted"],
          ([k,t,v["accepted"],pct(v["coverage"]),pct(v["accuracy"]),v["wrong"]] for k in ("fixed","challenge","attention","hybrid")
           for t,v in get(r,"blind",k)["selective"].items()))
    table(["Method","Stop rule","Accepted","Coverage","Selective accuracy","Branch disagreement","Unstable"],
          ([k,q,v["accepted"],pct(v["coverage"]),pct(v["accuracy"]),pct(v["disagreement"]),pct(v["unstable"])]
           for k in ("fixed","challenge") for q in ("persistent","veto") for v in [r["stopping"]["blind"][k][q]]))
    lines.append("## Unknown sources at eight answers")
    lines.append("Each unknown source contributes 40 decisions. FR is known false rejection. FA is unknown false acceptance. Distance is shared within an order. Singleton decisions use conformal candidate sets. No threshold was selected on either unknown.")
    table(["Method","Rule","Known accuracy if accepted","Coverage","FR","Tiny FA","Danube FA","Tiny AUROC","Danube AUROC"],
          ([k,name,pct(v["known"]["accuracy"]),pct(v["known"]["coverage"]),pct(v["false_reject"]),
            *map(pct,v["false_accept"]),*([round(x,3) for x in v["auroc"]] if "auroc" in v else ["—","—"])]
           for k,methods_v in r["unknown"]["8"].items() for name,v in methods_v["rules"].items()))
    return "\n\n".join(lines)+"\n"


def chart(r):
    lines=['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="620" viewBox="0 0 1120 620">',
        '<title>Eight-answer attribution by source, fixed versus challenger</title>',
        '<rect width="1120" height="620" fill="#fafbfc"/><g font-family="Segoe UI,Arial,sans-serif" fill="#152d3d">']
    def t(x,y,s,size=16,anchor="start",bold=400):
        lines.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{bold}">{s}</text>')
    t(36,38,"MIRA    /    PILOT 06    •    BLIND INSTRUCTION",14,bold=700)
    t(36,82,"Which deployments benefit from reconsideration?",31,bold=700)
    t(36,112,"Exact recall   ·   40 decisions per deployment   ·   8 responses   ·   10 candidates",17)
    t(893,148,"Fixed",16,"end",600)
    t(1060,148,"Challenge",16,"end",600)
    for pct_value in (0,25,50,75,100):
        x=203+5.6*pct_value
        t(x,148,str(pct_value)+"%",13,"middle")
        lines.append(f'<path d="M{x} 158 V558" stroke="#d9e3e9"/>')
    for i,label in enumerate(LABELS[:10]):
        y=181+40*i
        if i==1:
            lines.append(f'<rect x="23" y="{y-18}" width="1064" height="37" rx="4" fill="#fff0d2"/>')
        t(36,y+5,label,17,bold=600 if i==1 else 400)
        for k,c,dy,col in [("fixed","#4561aa",-6,893),("challenge","#008271",6,1060)]:
            value=get(r,"blind",k)["recall"][i]
            lines.append(f'<rect x="203" y="{y+dy-4}" width="{560*value}" height="8" rx="3" fill="{c}"/>')
            lines.append(f'<circle cx="{col-70}" cy="{y}" r="5" fill="{c}"/>')
            t(col,y+5,pct(value)+"%",16,"end",600)
    t(36,596,"Highlighted row is the prespecified endpoint. Paired differences on the other nine sources are exploratory.",15)
    return "\n".join(lines+["</g></svg>"])


def export(names):
    ensure(len(set(names))==2 and all(re.fullmatch("p6-[0-9]+",n) for n in names),"two runs")
    paths=[direct(ROOT/"runs"/name) for name in names]
    r=file(paths[0]/"results.json")
    ensure(r==file(paths[1]/"results.json") and r["dataset"]==file(REPORT)["sha256"],"reproduction")
    ensure(r["quality_pass"]==file(REPORT)["passed"] and r["labels"]==LABELS,"audit mismatch")
    artifacts={"decisions.npz","linear.npz"}|{f"net-{flag}-{seed}.safetensors" for flag in (0,1) for seed in (17,43,91)}
    ensure(set(r["hashes"])==artifacts,"artifact list")
    for folder in paths:
        ensure(file(folder/"training.json")["status"]=="complete","failed run")
        for f,h in r["hashes"].items():
            ensure(re.fullmatch("[a-z0-9.-]+",f) and digest(direct(folder/f))==h,"artifact drift")
        with np.load(folder/"decisions.npz",allow_pickle=False) as data:
            for e,curves in r["scenarios"].items():
                for n,block in curves.items():
                    for k,stats in block["methods"].items():
                        pred=data[f"{e}-{n}-{k}"].argmax(2)
                        ensure((pred==np.arange(10)).mean()==stats["accuracy"],"score drift")
            ensure(primary(data["blind-8-challenge"],data["blind-8-fixed"])==r["primary"],"primary drift")
    r["runs"]={p.name:file(p/"training.json") for p in paths}
    save(DIR/"pilot6.json",r)
    write("pilot6-tables.md",tables(r))
    write("pilot6-curves.csv",export_csv(r))
    write("pilot6-recall.svg",chart(r))
    print("Verified",r["hashes"])


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("names",nargs=2)
    export(parser.parse_args().names)
