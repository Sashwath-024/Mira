"""Aggregate tables, including abstention costs and provenance limits."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[2]/"reports"
def load(k):
    return json.loads((ROOT/("current-"+k+".json")).read_text(encoding="utf8"))
def ratio(x,n):
    return f"{x}/{n}" if n else "—"
def render():
    exact=load("exact")["runs"]
    first=load("family")["tests"]
    safe=load("consensus")["tests"]
    out=["# Frontier results by task","",
    "Each row uses a single response. Experiments with overlapping subsets must never be summed. All closed scores count unusable attempts as failures. The scientific complete-case row is the predeclared paired comparison.","",
    "## Exact release, forced choice","",
    "All model columns show correct counts. Scratch averages probabilities across three seeds. The ensemble gives one vote each in probability space to word, character and scratch models.","",
    "| Fit | Test | Attempts | Word | Character | Scratch | Ensemble |","|---|---|---:|---:|---:|---:|---:|"]
    def line(k,s,r):
        cells=" | ".join(str(r["scores"][m]["correct"]) for m in ("word","char","scratch","mean"))
        out.append(f"| {k} | {s} | {r['n']} | {cells} |")
    for k,d in exact.items():
        for s,r in d["tests"].items():
            line(k,s,r)
            if "paired" in r:
                line(k,"science, complete",r["paired"])
    out.extend(["","## Family check","",
    "Prior and new are forced three-family macro recalls. Prior uses the previous lab's ranking restricted to the three families. The conservative display applies agreement and calibration. Its accuracy counts only accepted known replies. The last two columns compare false accepts on outside families at the same known count, with possible ties. The reference is a diagnostic cutoff chosen on each test. A dash means the comparison has no denominator.","",
    "| Source | Prior | New | Known coverage | Correct among retained | Outside accepted | Prior at matched count |",
    "|---|---:|---:|---:|---:|---:|---:|"])
    for k,d in safe.items():
        a,b=d["known"],d["outside"]
        out.append(f"| {k} | {first[k]['prior']['macro']:.1%} | {first[k]['target']['macro']:.1%} | {ratio(a['accepted'],a['n'])} | {ratio(a['correct'],a['accepted'])} | {ratio(b['accepted'],b['n'])} | {ratio(b['reference'],b['n']) if a['accepted'] else '—'} |")
    out.extend(["","## Version coverage in the three-family test","",
    "These counts measure correct family assignments by reported release before abstention. Science includes all recorded reasoning settings. Repeated efforts share questions. Only ten high-effort form cases per label are available. Older labels may be aliases.","",
    "| Reported version | Forms | Science | Tutoring replay | Exact training panel |",
    "|---|---:|---:|---:|---|"])
    for name in sorted(safe["forms"]["per"]):
        cells=[]
        for k in ("forms","science","sensus"):
            a=first[k]["target"]["per"].get(name)
            cells.append(ratio(a["right"],a["n"]) if a else "—")
        panel=", ".join(k for k in ("four","six") if name in exact[k]["labels"]) or "—"
        out.append("| "+" | ".join([name]+cells+[panel])+" |")
    out.extend(["","## Outside families","",
        "Known negatives are Mistral, Llama and the calibration Gemma settings. Kimi uses writing prompts seen in fitting. The December positives for that row come from a different collection round. The essay comparison uses only Claude as known. Grok and the historical tasks are exposed replays.","",
        "| Test | Outside | Accepted | Matched prior |","|---|---|---:|---:|"])
    for k,d in safe.items():
        for m,r in d["per"].items():
            if m.startswith(("gpt-","claude-","gemini-")):
                continue
            out.append(f"| {k} | {m} | {ratio(r['accepted'],r['n'])} | {ratio(r['reference'],r['n']) if d['known']['accepted'] else '—'} |")
    (ROOT/"current-tables.md").write_text("\n".join(out)+"\n",encoding="utf8")
if __name__=="__main__":
    render()
