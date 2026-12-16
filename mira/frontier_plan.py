"""Read-only inputs for the December frontier roadmap. Never contacts an endpoint."""
import csv
import io
import json
from math import ceil, log
from statistics import mean
from .plan import ROOT, load_inputs, validate
from .storage import direct

DATE="2026-12-16"
DIRECTIONS={
    "openai":"https://developers.openai.com/api/docs/models",
    "anthropic":"https://platform.claude.com/docs/en/models/overview",
    "google":"https://aistudio.google.com/docs/models",
    "deepseek":"https://api-docs.deepseek.com/quick_start/pricing/",
    "xai":"https://docs.grok.com/developers/models",
    "mistral":"https://docs.mistral.ai/models",
    "alibaba":"https://www.alibabacloud.com/help/en/model-studio/models",
}


def queue():
    cfg,rows,h=load_inputs()
    validate(cfg,rows)
    if h!="c53e92299a1a6e15a92f8a89ad26e9c07afe654f7e51e86eea3e48d307649662":
        raise ValueError("Refresh requires a new dated source review")
    out=[]
    for x in rows:
        route=x["official_api_candidate"]
        priority=("alias conflict" if route=="deepseek-flash" else
                  "verify free lead" if x["free_lead"] else
                  "verify weight provenance" if x["weight_lead"] else
                  "verify direct access" if route else "resolve identity")
        out.append([f"hist-{int(x['rank']):03}",x["organization"],x["model_version_label"],
            x["effort"],x["arena_label"],route,priority,"historical only","hold",DIRECTIONS.get(x["organization"],"")])
    out.append(["new-001","deepseek","DeepSeek-V4.1-Flash-1214","","","deepseek-flash",
                "verify snapshot and terms","documented alias only","hold",DIRECTIONS["deepseek"]])
    stream=io.StringIO()
    writer=csv.writer(stream,lineterminator="\n")
    writer.writerow(["lead_id","organization","candidate_label","effort_lead","historical_label","id_lead",
                     "next_review","evidence","collection_status","reference"])
    writer.writerows(out)
    return stream.getvalue()


def floor_score(data,method,n):
    modes=("base","tight","new")
    cells=[]
    totals=[]
    for condition in modes:
        item=data["scenarios"][condition][str(n)]["methods"][method]
        recall=item["recall"]
        count=item["episodes"]
        if len(recall)!=len(data["labels"]) or abs(mean(recall)-item["accuracy"])>1e-8:
            raise ValueError("expected class-balanced data")
        totals.append(item["accuracy"])
        cells.extend((v,condition,name) for v,name in zip(recall,data["labels"],strict=True))
    value,env,model=min(cells)
    return [n,method,count//len(recall),*(round(100*x,2) for x in (mean(totals),min(totals),value)),
            model,env,sum(v==0 for v,_,_ in cells)]


def scorecard():
    data=json.loads((ROOT/"reports/pilot5.json").read_text(encoding="utf8"))
    out=io.StringIO()
    w=csv.writer(out,lineterminator="\n")
    w.writerow(["slots","method","episodes_per_cell","mean_exact_pct","worst_environment_pct",
                "worst_cell_recall_pct","one_worst_source","one_worst_environment","zero_recall_cells"])
    for n in (1,2,4,8,16,24,32,64):
        for method in ("control","raw","joint","attention","contrastive","hybrid"):
            w.writerow(floor_score(data,method,n))
    return out.getvalue()


def zero_event_units(rate,alpha=.05):
    if not 0<rate<1 or not 0<alpha<1:
        raise ValueError("probabilities must be strictly between zero and one")
    return ceil(log(alpha)/log(1-rate))


def main():
    for path,text in [(ROOT/f"catalogue/frontier-review-{DATE}.csv",queue()),
                      (ROOT/"reports/pilot5-robustness-floor.csv",scorecard())]:
        path=direct(path)
        if path.exists():
            if path.read_text(encoding="utf8")!=text:
                raise ValueError("Existing report differs")
        else:
            with path.open("x",encoding="utf8",newline="") as f:
                f.write(text)
        print(path.name,len(text.splitlines())-1,"rows")
    print("Independent zero-event units for 5% and 1% bounds",zero_event_units(.05),zero_event_units(.01))


if __name__=="__main__":
    main()
