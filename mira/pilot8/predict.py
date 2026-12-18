"""Local inference. No network, response logging or generated code execution."""
import argparse,json,re,sys
import numpy as np
from threadpoolctl import threadpool_limits
from .audit import IDENTITY
from .collect import GRID,LABELS,ROOT,file,ensure,digest,direct
from .evaluate import REPORT
from .model import infer,verified_index,library,BUDGETS


def questions(panel):
    ensure(type(panel) is int and 28<=panel<=59,"select a panel from 28 through 59")
    return [x["question"] for x in GRID[panel]]


class Identifier:
    def __init__(self,panel=28):
        self.questions=questions(panel)
        self.panel=panel
        report=file(REPORT)
        run=next(iter(report["runs"]))
        ensure(re.fullmatch(r"p8-\d+",run) and report["known"]==LABELS[:10],"model receipt")
        path=direct(ROOT/"runs"/run/"model.npz")
        ensure(digest(path)==report["files"]["model.npz"],"model drift")
        with np.load(path,allow_pickle=False) as f:
            self.model={k:f[k] for k in f.files}
        self.cuts={n:report["budgets"][str(n)]["cut"] for n in BUDGETS}
        ensure(report["dataset"]==file(ROOT/"reports/pilot8-quality.json")["sha256"],"dataset")
        self.bank=library(verified_index(),panel)

    def identify(self,answers):
        ensure(type(answers) is list and len(answers) in BUDGETS and
               all(type(t) is str and 0<len(t.strip()) and len(t)<=8192 and
                   not re.search(r"[\ud800-\udfff]",t) for t in answers),
               "supply the first 1, 2, 4 or 8 nonempty UTF-8 answers in order, up to 8192 characters each")
        n=len(answers)
        q=np.array([[[*map(lambda t:IDENTITY.sub("[redacted]",t),answers),*([""]*(8-n))]]],dtype=object)
        with threadpool_limits(limits=1):
            z,match,_=infer(self.model,([self.panel],self.bank[None],q))[n]
        order=np.argsort(-z["fusion"][0,0],kind="stable")
        ranked=[LABELS[i] for i in order[:3]]
        ok=bool(match[0,0]>=self.cuts[n])
        return dict(panel=self.panel,answers=n,accepted=ok,nearest=ranked if ok else [],
            status="Experimental ranking among ten local configurations" if ok else "Insufficient reference similarity",
            limitation="Uncalibrated ranking. An unfamiliar model can still receive a match.")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--panel",type=int,choices=range(28,60),default=28)
    parser.add_argument("--predict",action="store_true",help="read a JSON array of responses on standard input")
    args=parser.parse_args()
    if args.predict:
        raw=sys.stdin.buffer.read(262145)
        ensure(len(raw)<=262144,"input too large")
        output=Identifier(args.panel).identify(json.loads(raw))
    else:
        output=questions(args.panel)
    print(json.dumps(output,indent=2))


if __name__=="__main__":
    main()
