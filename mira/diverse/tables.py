"""Human-readable aggregate tables. No raw replies or keys."""
from .fusion import RESULT,file,ROOT,ensure

NAMES={"mer":"Mer · exposed replay","sensus":"SENSUS · tutoring","julis":"Julis · Slovak","memory":"Polyarti · memory",
       "alpaca":"AlpacaEval · held-out instructions","domain":"MAABench · exposed new-task replay"}
METHODS={"prior":"Previous fusion","complete":"Full-family character","mixed":"Mixed character","word":"Mixed word",
         "shape":"Formatting","neural":"Updated neural","no_neural":"Fusion without neural","combined":"New fusion"}


def fmt(x):
    return "—" if x is None else f"{100*x:.2f}%"


def build(a,sensitivity):
    lines=["# Single-response comparison","",
           "Every prediction chose among the same five families. Forced accuracy counts every known attempt, including failures. The main tutoring result averages versions within each family, families within each case, then cases within each problem group. Other tables show pooled counts unless marked balanced. Intervals resample whole groups or prompts.",""]
    for key,name in NAMES.items():
        group=a["groups"][key]
        outside=group["attempts"]-group["methods"]["combined"]["known"]
        lines+=["## "+name,"",f"{group['attempts']:,} attempts · {outside:,} outside the candidate list · {group['groups']:,} groups · {group['invalid']} unusable slots",""]
        if "paired" in group:
            b=group["paired"]
            l,r=b["interval"]
            lines+=[f"Paired gain {100*b['gain']:+.2f} points with 95% interval {100*l:+.2f} to {100*r:+.2f}.",""]
        lines+=["| Classifier | Right / known | Forced | Equal families | Equal groups and families | Retained | Right among retained |",
                "|---|---:|---:|---:|---:|---:|---:|"]
        for m,label in METHODS.items():
            r=group["methods"][m]
            lines.append(f"| {label} | {r['correct']}/{r['known']} | {fmt(r['accuracy'])} | {fmt(r['balanced'])} | {fmt(r['group_macro'])} | {fmt(r['coverage'])} | {fmt(r['selective'])} |")
        lines+=["","The table above applies only the score threshold for retention. Below, both filters additionally require a plausible absolute neural likelihood. Lab display also requires over 20 visible characters.","",
                "| System and rule | Retained / known | Coverage | Right among retained | Right per attempt | Outside accepted |","|---|---:|---:|---:|---:|---|"]
        for m in ("prior","combined"):
            b=group["methods"][m]
            for rule in ("score","both","display"):
                r=b if rule=="score" else b[rule]
                outside=", ".join(f"{label} {d['accepted']}/{d['n']}" for label,d in r["outside"].items()) or "—"
                lines.append(f"| {METHODS[m]} · {rule} | {r['accepted']}/{r['known']} | {fmt(r['coverage'])} | {r['correct_accepted']}/{r['accepted']} ({fmt(r['selective'])}) | {fmt(r['yield_known'])} | {outside} |")
        lines+=["","| Known family | Previous recall | New recall |","|---|---:|---:|"]
        for j,r in group["methods"]["combined"]["recall"].items():
            lines.append(f"| {j} | {fmt(group['methods']['prior']['recall'][j])} | {fmt(r)} |")
        lines+=["","| Diagnostic slice | Known attempts | Previous right | New right |","|---|---:|---:|---:|"]
        for k,z in sensitivity[key].items():
            if isinstance(z,dict):
                lines.append(f"| {k} | {z['n']} | {z['prior']} | {z['combined']} |")
        lines+=["","Short means fewer than 20 words. Unmatched means neither the normalized full text nor the neural token sequence appeared in training. Each pair of slices partitions the same known attempts.",""]
    return "\n".join(lines)


if __name__=="__main__":
    report=build(file(RESULT),file(ROOT/"reports/diverse-sensitivity.json"))
    dst=ROOT/"reports/diverse-tables.md"
    if dst.exists():
        ensure(dst.read_text(encoding="utf8")==report,"drift")
    else:
        with dst.open("x",encoding="utf8",newline="") as f:
            f.write(report)
