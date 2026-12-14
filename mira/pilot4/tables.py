"""Render a human-readable slice of the frozen metrics."""
import json
from .collect import ROOT,atomic_text
from .route import POLICIES,BUDGETS
from .tasks import KIND


def render(r):
    lines=["# Pilot 4 | Measurement tables",
           "All accuracies are percentages. Top-1 always uses eight labels unless marked as a restricted comparison. Blank support is shown as an em dash. [Study](pilot4.md) · [Complete metrics](pilot4.json) · [CSV](pilot4-curves.csv)"]
    def table(header,rows):
        lines.append("| "+" | ".join(header.split("/"))+" |\n|"+"---|"*(header.count("/")+1)+"\n"+
                     "\n".join("| "+" | ".join(map(str,row))+" |" for row in rows))
    def pct(v):
        return "—" if v is None else f"{v*100:.1f}"
    policies=r["policies"]
    def score(p,n):
        return policies[p]["methods"]["fusion"][str(n)]
    def metrics():
        for n in BUDGETS:
            for p in POLICIES:
                s=score(p,n)
                c=policies[p]["costs"][str(n)]
                yield [n,p,pct(s["accuracy"]),"–".join(map(pct,s["ci"])),pct(s["macro_f1"]),
                       *[f"{s[x]:.3f}" for x in ("nll","brier","ece")],
                       f'{c["physical"]:.2f}',f'{c["valid_answers"]:.2f}',round(c["tokens"])]
    lines.append("## Primary fusion, all attempted episodes")
    table("Slots/Order/Exact/Panel 95%/F1/NLL/Brier/ECE/Attempts/Valid/Tokens",metrics())
    lines.append("## Architectures and controls under a shared random schedule")
    table("Method/"+"/".join(map(str,BUDGETS))+"/32-call F1/32-call ECE",
          ([k,*[pct(v[str(n)]["accuracy"]) for n in BUDGETS],pct(v["32"]["macro_f1"]),
            round(v["32"]["ece"],3)] for k,v in policies["random"]["methods"].items()))
    lines.append("## Pair-specific accuracy")
    lines.append("Each row uses 32 episodes. Swaps are predictions of the paired sibling among all eight. Restricted accuracy reranks the same scores with two labels. Pair membership is supplied only for that diagnostic.")
    for key in score("fixed",8)["pairs"]:
        i,j=map(int,key.split("-"))
        lines.append("### "+" and ".join(r["labels"][idx] for idx in [i,j]))
        table("Order/"+"/".join(map(str,BUDGETS))+"/32 swaps/32 restricted",
              ([p,*[pct(score(p,n)["pairs"][key]["eight_way"]) for n in BUDGETS],
                *[pct(score(p,32)["pairs"][key][k]) for k in ("swaps","restricted")]] for p in POLICIES))
    lines.append("## Development utility and held outcomes")
    lines.append("Four development choices are in fold order. The held accuracy uses one A+B draw averaged across both draws. No held score determined these choices.")
    d=r["diagnostics"]
    table("Pair/Fold 0/Fold 1/Fold 2/Fold 3",([" vs ".join(r["labels"][int(i)] for i in k.split("-")),*v] for k,v in d["development_top"].items()))
    table("Category/All/Small Qwen/Larger Qwen/LFM/Format after omission/Fusion after omission",
          ([k,pct(v["paired_accuracy"]),*[pct(v["pairs"][i]["eight_way"]) for i in ("1-2","5-6","3-4")],
            pct(d["omit"]["format"][k]),pct(d["omit"]["fusion"][k])] for k,v in d["types"].items()))
    lines.append("Omission removes the four answers of the indicated category at inference, leaving 28 slots. The classifier is unchanged.")
    lines.append("## Collection quality and self-review")
    lines.append("Valid counts by condition. Review columns count valid paired attempts meeting both key and format before and after review. Both directions matter.")
    def source_rows():
        for label in r["labels"]:
            v=d["types"]["review"]["by_source"][label]
            yield [label,*[r["meta"]["audit"]["sources"][label+"/"+e]["valid"] for e in ("native","shift","plain","cpu")],
                   v["both"],v["fail_to_pass"],v["pass_to_fail"]]
    table("Label/Native of 512/Shift of 128/Plain of 32/CPU of 8/Review pairs/Repairs/Regressions",source_rows())
    lines.append("## Environment transfer")
    lines.append("Compare eight first-arm slots per episode. Full scores retain invalid slots as zero evidence. Matched columns use jointly valid answers and exclude empty episodes. Common columns also require all eight sources to complete a prompt in both conditions, dropping empty panels. Comparison populations differ. Environmental probability metrics in JSON use unscaled logits.")
    for name,v in r["environments"].items():
        lines.append(f'### {name} · {v["joint_valid"]} of {v["attempted"]} jointly valid responses · {v["common_calls"]} shared tasks · {v["empty_matched"]} empty matched episodes')
        table("Method/Native/Other/Matched native/Matched other/Common native/Common other",
              ([k,pct(m["native"]["accuracy"]),pct(m["shifted"]["accuracy"]),
               *[pct(m[x]) for x in ("supported_native","supported_shifted","common_native","common_shifted")]]
               for k,m in v["methods"].items() if k in ("raw","format","normalized","fusion","behaviour","joint","encoder","cnn")))
    lines.append("## Selective decisions and hard caps")
    table("Policy/Coverage/Accuracy if accepted/Accepted and correct/Slots/Attempts/Tokens",
          ([p,pct(v["coverage"]),pct(v["accuracy"]),pct(v["accepted_correct_per_episode"]),
            round(v["calls"],2),round(v["physical"],2),round(v["tokens"])] for p in POLICIES for v in [policies[p]["stop"]]))
    if r["meta"]["audit"]["token_guard"]:
        table("Token cap/Order/Exact/Mean slots/Mean attempts/Mean tokens/Max tokens/Mean unused",
              ([cap,p,pct(v["accuracy"]),round(v["calls"],2),round(v["physical"],2),round(v["tokens"]),v["maximum"],round(v["unused"])]
               for p in POLICIES for cap,v in policies[p]["hard"].items()))
    return "\n\n".join(lines)+"\n"


if __name__=="__main__":
    atomic_text(ROOT/"reports/pilot4-tables.md",render(json.loads((ROOT/"reports/pilot4.json").read_text())))
