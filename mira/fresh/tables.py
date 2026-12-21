"""Render denominators and descriptive comparisons from the frozen reports."""
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]/"reports"

def render():
    out=["# Conversation comparisons","",
         "Forced accuracy counts every known reply. Macro averages family recall. Coverage counts known replies retained by the frozen filter. Selective accuracy uses retained known replies only. Outside cells show false accepts at the frozen cutoff and at approximately 80% family-balanced known coverage, in that order. Matched cutoffs are test diagnostics only.","",
         "The reference word model has a separate calibration in each study. The first study used shared chats alone. The exploratory studies recalibrated on four domains. The two additional Alpaca comparisons reuse the same known replies. Never sum across rows.",""]
    for name in ("fresh","fresh-transfer","fresh-balanced"):
        data=json.loads((ROOT/(name+".json")).read_text())
        out.extend(["## "+name,"","| Source | Method | Correct | Macro | Coverage | Selective | Outside, frozen and matched |",
            "|---|---|---:|---:|---:|---:|---|"])
        for key,methods in data["tests"].items():
            for method,r in methods.items():
                if not isinstance(r,dict):
                    continue
                a=r["known"]
                outside=", ".join(f"{k} {v['accepted']}/{v['n']} and {v['matched']}/{v['n']}" for k,v in r.get("outside",{}).items())
                out.append(f"| {key} | {method} | {a['correct']}/{a['n']} | {r['macro']:.1%} | {a['accepted']}/{a['n']} | {a['retained_correct']}/{a['accepted']} | {outside} |")
        out.append("")
    (ROOT/"fresh-tables.md").write_text("\n".join(out),encoding="utf8")

if __name__=="__main__":
    render()
