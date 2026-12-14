"""Independent artifact checks for a completed evaluation. Never expose the raw response files."""
import argparse
import json
import re
from collections import Counter
from hashlib import sha256
from zipfile import ZipFile

from .assets import BASE, digest
from .audit import require
from .collect import ROOT, LABELS, PARENTS
from mira.storage import direct


def verify(directory):
    r=json.loads(direct(directory/"report.json").read_text(encoding="utf8"))
    require(r["status"]=="complete","unfinished evaluation")
    for name,expected in r["hashes"].items():
        require(re.fullmatch("[A-Za-z0-9.-]+",name) and digest(directory/name)==expected,"run digest mismatch")
    records=json.loads((directory/"files.json").read_text())
    require(sha256(json.dumps(records,sort_keys=True).encode()).hexdigest()==r["audit"]["record_sha256"],
            "record manifest mismatch")
    archive=direct(BASE/("MIRA-DB-pilot2-v1-"+r["audit"]["record_sha256"][:12]+".zip"))
    with ZipFile(archive) as z:
        require(z.testzip() is None,"archive integrity")
        require(json.loads(z.read("audit.json"))==r["audit"],"archive audit mismatch")
        for name,h in records.items():
            require(sha256(z.read("records/"+name)).hexdigest()==h,"archive record drift")
    for arm,data in r["arms"].items():
        rows=json.loads((directory/(arm+".json")).read_text())
        require(set(rows)==set(data["metrics"]),"missing model")
        parents=r["audit"]["complete" if arm=="full" else "strict"]
        expected_keys={(s,p,v,i) for p in parents for s in LABELS for v in "AB" for i in (1,2)}
        for name,values in rows.items():
            keys={tuple(row[:4]) for row in values}
            expected=expected_keys
            if name in {"repeat","ordered","interaction","single_A"}:
                expected={k for k in expected if k[2]=="A" and (name!="repeat" or k[3]==1)}
            require(len(keys)==len(values) and keys==expected,"prediction grid mismatch")
            matrix=[[0]*len(LABELS) for _ in LABELS]
            counts=Counter()
            for actual,p,_,_,pred in values:
                matrix[LABELS.index(actual)][LABELS.index(pred)]+=1
                counts[PARENTS[p][0]]+=int(actual==pred)
            m=data["metrics"][name]
            require(m["confusion"]==matrix and m["correct"]==sum(counts.values()),"score mismatch")
            require(all(counts[d]==a for d,(a,_) in m["families"].items()),"fold mismatch")
        require(data["contrast"]["correct_difference"]==
                data["metrics"]["interaction"]["correct"]-data["metrics"]["ordered"]["correct"],"effect mismatch")
    require(r["arms"]["strict"]["length_range"]==[32,32],"unequal strict lengths")
    return {"verified_artifacts":len(r["hashes"]),"records":len(records),"archive_sha256":digest(archive),
            "models_checked":sum(len(data["metrics"]) for data in r["arms"].values())}


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("run")
    run=parser.parse_args().run
    if not re.fullmatch("pilot2-[0-9]+",run):
        parser.error("Expected a pilot2 run directory name")
    print(verify(direct(ROOT/"runs"/run)))
