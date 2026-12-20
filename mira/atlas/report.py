"""Render private aggregate tables. Never embed generated replies."""
from .evaluate import RESULT,ROOT,file,ensure
from .data import REPORT,LABELS


def tables(a,data):
    parts=["# Five-family benchmark tables","","Scores are percentages. Coverage is the share of known answers retained. Selective accuracy is the fraction right among those retained. Yield counts correct retained answers divided by all known attempts. Unfamiliar acceptance is the fraction of each outside group retained. The research interface requires both filters. Its input length guard is separate.",""]
    for group,title in (("domain","New tasks"),("test","New items from familiar tasks"),("version","Newer reported versions"),("joint","Newer versions and tasks"),("stress","Different publisher")):
        v=a["groups"][group]
        parts.extend([f"## {title}","","| Method | Right / known | Accuracy | Weakest recall | Confidence coverage | Confidence selective | Both coverage | Both selective | Both yield |","|---|---:|---:|---:|---:|---:|---:|---:|---:|"])
        def fmt(x):
            return "—" if x is None else f"{100*x:.2f}"
        for m,r in v.items():
            c,b=r["confidence"],r["both"]
            ns=[r["accuracy"],r["weakest"],c["coverage"],c["selective"],b["coverage"],b["selective"],b["per_attempt"]]
            parts.append(f"| {m} | {r['correct']}/{r['n']} | "+" | ".join(map(fmt,ns))+" |")
        parts.extend(["","| Fusion family | Recall |","|---|---:|"])
        parts.extend([f"| {m} | {fmt(z)} |" for m,z in v["fusion"]["recall"].items()])
        parts.append("")
        if group=="stress":
            parts+=["| Fusion rule | Known coverage | Selective | Qwen accepted | Grok accepted |","|---|---:|---:|---:|---:|"]
            for name in ("confidence","absolute","both"):
                b=v["fusion"][name]
                parts.append(f"| {name} | {fmt(b['coverage'])} | {fmt(b['selective'])} | {fmt(b['outside']['Qwen']['rate'])} | {fmt(b['outside']['Grok']['rate'])} |")
            parts.append("")
    parts+=["## Replies exceeding 192 tokens","","| Split | GPT | Claude | Gemini | Mistral | Llama | Qwen | Grok |","|---|---:|---:|---:|---:|---:|---:|---:|"]
    for s in data["counts"]:
        row=[data["stats"].get(f"{s}/{j}") for j in range(7)]
        parts.append("| "+s+" | "+" | ".join(f"{v['capped']}/{v['n']}" if v else "—" for v in row)+" |")
    return "\n".join(parts)+"\n"


if __name__=="__main__":
    target=ROOT/"reports/atlas-tables.md"
    text=tables(file(RESULT),file(REPORT))
    if target.exists():
        ensure(text==target.read_text(encoding="utf8"),"tables changed")
    else:
        with target.open("x",encoding="utf8") as f:
            f.write(text)
