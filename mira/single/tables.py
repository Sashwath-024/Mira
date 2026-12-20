"""Export aggregate comparisons. No answer text, identifiers or weights."""
import csv, io
from pathlib import Path
import json

REPORTS=Path(__file__).resolve().parents[2]/"reports"
FIELDS=("n","correct","accuracy","family","accepted","coverage","correct_accepted","selective","unknown","false_accept","fa")


def render(results):
    stream=io.StringIO()
    table=csv.writer(stream,lineterminator="\n")
    table.writerow(("slice","method",*FIELDS))
    for group,methods in sorted(results.items()):
        for name,row in sorted(methods.items()):
            table.writerow((group,name,*(row.get(k) for k in FIELDS)))
    return stream.getvalue()


if __name__=="__main__":
    report=json.loads((REPORTS/"single-results.json").read_text(encoding="utf8"))
    text=render(report["results"])
    target=REPORTS/"single-tables.csv"
    if target.exists():
        if target.read_text(encoding="utf8")!=text:
            raise ValueError("archived table differs")
    else:
        with target.open("x",encoding="utf8",newline="") as f:
            f.write(text)
