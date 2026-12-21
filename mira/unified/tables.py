"""Publish denominators without original responses or private identifiers."""
from pathlib import Path
import json

def main():
    root=Path(__file__).resolve().parents[2]/"reports"
    def read(k):
        return json.loads((root/("unified-"+k+".json")).read_text(encoding="utf8"))
    results=read("screen")["tests"]
    results["more_gpt"]=read("extra")["results"]
    exact=read("exact")
    train=read("audit")["counts"]
    out=["# Unified results","",
         "Counts are answers, including repeated settings. Do not add overlapping tests. The GPT-only rows do not estimate multi-family accuracy. The last column uses the older ranking at the new number of known answers retained. It is a diagnostic comparison, with no test-based cutoff in the application.","",
         "| Source | Known retained | Right among retained | Correct per attempt | Outside passed | Older matched outside |",
         "|---|---:|---:|---:|---:|---:|"]
    for k,r in results.items():
        n,a,c=r["revised"]["known"]
        m,b,_=r["revised"]["outside"]
        prior=r["prior_matched"]["outside"][1]
        out.append(f"| {k} | {a}/{n} | {c}/{a} | {c/n:.1%} | "+(f"{b}/{m} | {prior}/{m}" if m else "— | —")+" |")
    out.extend(["","Grok was enrolled as an outside example. The two RISE rows use the same known pool. SENSUS tests Qwen, Julis tests DeepSeek, Alpaca pools those two. The supplementary GPT count comes from the corrected full-grid exclusion.","",
        "## Twenty candidates on every attempt","",
        "The table uses raw choice text in the original research run. See unified-replay.json for the application's canonical JSON check. Dashes mean the source had no examples for that label. Cells show hits divided by attempts.","",
        "| Label | Fit | Choice | Science | Forms | Magazines | Minutes |",
        "|---|---:|---:|---:|---:|---:|---:|"])
    for m in exact["labels"]:
        row=[m,str(train[m])]
        for k in ("prong4","science","forms","magazine_pages","general_meeting_minutes"):
            r=exact["tests"][k]["mean"]["per"].get(m)
            row.append(f"{r['correct']}/{r['n']}" if r else "—")
        out.append("| "+" | ".join(row)+" |")
    out.extend(["","## Forced version comparisons","","| Source | Attempts | Word | Character | Combined | Style challenger |",
                "|---|---:|---:|---:|---:|---:|"])
    for k,r in exact["tests"].items():
        hits=" | ".join(str(r[j]["correct"]) for j in ("word","char","mean"))
        out.append(f"| {k} | {r['mean']['n']} | {hits} | {read('style')['tests'][k]['correct']} |")
    (root/"unified-tables.md").write_text("\n".join(out)+"\n",encoding="utf8")
if __name__=="__main__":
    main()
