"""Render static SVG and tidy policy curves directly from the aggregate report."""
import csv
import json
from io import StringIO
from .collect import ROOT,atomic_text

REPORTS=ROOT/"reports"


def chart(r):
    pol=r["policies"]
    csvfile=StringIO(newline="")
    writer=csv.writer(csvfile,lineterminator="\n")
    writer.writerow(["policy","method","calls","accuracy","low95","high95","macro_f1","nll_raw","nll_cal",
                     "brier_cal","ece_cal","mean_input_tokens","mean_output_tokens"])
    for policy,d in pol.items():
        for method,curve in d["methods"].items():
            for n,v in curve.items():
                b=d["budgets"][n]
                writer.writerow([policy,method,n,v["accuracy"],*v["ci"],v["macro_f1"],v["raw"]["nll"],
                                 v["calibrated"]["nll"],v["calibrated"]["brier"],v["calibrated"]["ece"],
                                 b["mean_input"],b["mean_output"]])
    atomic_text(REPORTS/"pilot3-curves.csv",csvfile.getvalue())
    elements=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 610" width="1120" height="610" role="img" aria-labelledby="title">',
              '<title id="title">MIRA pilot 3. Attribution accuracy by response budget</title>',
              '<rect width="1120" height="610" fill="#fbfcfa"/>',
              '<g font-family="Segoe UI, sans-serif" fill="#122d36">']
    def label(x,y,t,sz=15,c="#122d36",bold=400,anchor="start"):
        elements.append(f'<text x="{x}" y="{y}" fill="{c}" font-size="{sz}" font-weight="{bold}" text-anchor="{anchor}">{t}</text>')
    def line(x,y,x2,y2,color,wide=1,dash="none"):
        elements.append(f'<line x1="{x}" y1="{y}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{wide}" stroke-dasharray="{dash}"/>')
    label(44,36,"MIRA     /     PILOT 03                                      5 DEPLOYMENTS    ·    50 EPISODES",14,"#13695f",650)
    label(44,81,"How accuracy changes with more responses",34,bold=700)
    label(44,112,"Held-out task panels  ·  Five-way top-1 accuracy  ·  Equal call limits, variable token use",18,"#46616b")
    colors=["#087f73","#3655b3","#b14c18"]
    specs=[[("random","combined","Combined"),("random","char","Character"),("random","length","Length")],
           [("random","combined","Random"),("adaptive","combined","Adaptive"),("fixed","combined","Fixed")]]
    for j,series in enumerate(specs):
        ox=85+545*j
        label(ox-40,161,["A    Evidence under random ordering","B    Question order with combined evidence"][j],19,bold=650)
        def y(v):
            return 478-335*v
        for pct in (20,40,60,80):
            yy=y(pct/100)
            label(ox-10,yy+5,f"{pct}%",14,"#526675",400,"end")
            line(ox,yy,ox+410,yy,"#99acae" if pct==20 else "#d8e0e0",1,"4 4" if pct==20 else "none")
        for i,n in enumerate([1,2,4,8,16]):
            label(ox+i*102.5,454,str(n),15,anchor="middle")
        label(ox+205,481,"Responses per episode",15,"#46616b",500,"middle")
        for i in (2,1,0):
            policy,m,title=series[i]
            color=colors[i]
            dash=["none","7 4","2 3"][i]
            legend=ox+i*151
            line(legend,187,legend+24,187,color,3,dash)
            label(legend+30,192,title,14,color,600)
            curve=pol[policy]["methods"][m]
            values=[curve[str(n)]["accuracy"] for n in (1,2,4,8,16)]
            points=[(ox+idx*102.5,y(val)) for idx,val in enumerate(values)]
            for a,b in zip(points,points[1:]):
                line(*a,*b,color,3,dash)
            for x,yy in points:
                elements.append(f'<circle cx="{x}" cy="{yy}" r="{4+i*1.7}" stroke="{color}" stroke-width="2" fill="#fbfcfa"/>')
            if not j or not i:
                label(points[-1][0]+13,points[-1][1]+5,f"{values[-1]:.0%}",15,color,700)
    line(44,510,1075,510,"#cad7d8")
    label(44,541,"At 16 calls all three policies use the same eight task pairs. Random ordering averages 20 permutations per episode.",16)
    label(44,571,"The dashed 20% line marks chance. These curves describe five local checkpoints on a development study.",15,"#46616b")
    elements.append("</g></svg>")
    atomic_text(REPORTS/"pilot3-curves.svg","\n".join(elements))


if __name__=="__main__":
    chart(json.loads((REPORTS/"pilot3.json").read_text(encoding="utf8")))
