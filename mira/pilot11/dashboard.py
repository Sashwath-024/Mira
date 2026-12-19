"""Generate a self-contained evidence viewer from aggregates only."""
import json
from .acquire import ROOT
from mira.pilot8.collect import file

HTML="""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>MIRA 11 · Published response trials</title>
<style>
*{box-sizing:border-box}body{background:#f5f4ef;color:#142e38;margin:auto;max-width:1060px;padding:4vw;font:16px/1.55 system-ui}
header{display:flex;justify-content:space-between;color:#11675f;font-weight:700;letter-spacing:.1em;font-size:13px}
h1{font:normal clamp(32px,5vw,56px)/1.05 Georgia;margin:.6em 0 .3em;letter-spacing:-.03em}
h2{font-size:20px;margin:26px 0 6px}p{max-width:820px;margin:10px 0 20px}
nav{display:flex;gap:16px;flex-wrap:wrap;justify-content:space-between;margin:24px 0}
select,button{font:inherit;color:inherit;padding:9px 15px;border-radius:8px;border:1px solid #afbfbe;background:white;cursor:pointer}
button[aria-pressed=true]{background:#104b49;color:white}button{margin-left:5px}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px}
article{background:white;border-radius:12px;padding:16px}strong{font-size:34px;display:block;font-weight:600;letter-spacing:-.04em}
small,footer{font-size:14px;color:#49626a}table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}
th,td{text-align:right;padding:9px 5px;border-bottom:1px solid #d8dedb}th:first-child,td:first-child{text-align:left}
th{font-size:13px}td:nth-child(2){width:22%}i{display:block;background:#188579;height:9px;border-radius:4px}
aside{padding:14px 18px;border-left:4px solid #b56d2e;background:#fff2df;margin-top:24px}
footer{margin-top:24px}a{color:#11675f}.wrap{overflow:auto}
</style>
<header><span>MIRA &nbsp; / &nbsp; 11</span><span>OFFLINE RESEARCH REPORT</span></header>
<h1>Which model answered?</h1>
<p>Compare the frozen verifier with a simple text similarity score. All results refer to published model labels. No live API identities were verified.</p>
<nav><select id="study" aria-label="Study"><option value="ground">Word associations · 9 settings</option><option value="psych">Questionnaire · 6 settings</option></select>
<div id="buttons">Replies <button>1</button><button>2</button><button>4</button><button>8</button></div></nav>
<section id="cards"></section>
<h2>How often did MIRA rank the right setting first?</h2>
<small id="note"></small>
<div class="wrap"><table><thead><tr><th>Publisher label</th><th></th><th>Recall</th><th>Accepted</th><th>Cosine recall</th></tr></thead><tbody id="rows"></tbody></table></div>
<h2>What happens when MIRA can decline?</h2>
<p id="risk"></p>
<aside id="control"></aside>
<footer>Each question has two reference replies per candidate. Repeated samples share prompts. The two studies use different labels and question types. Avoid comparing their percentages as if the candidate sets were identical. <a href="pilot11.md">Methods and attribution</a></footer>
<script>
const data=DATASET;
const $=id=>document.getElementById(id), pct=x=>(100*x).toFixed(1)+'%';
let n=4;
function render(){
 const d=data[$('study').value],a=d.main[n],v=a.verifier,s=a.selective,N=v.recall.length;
 const bad=a.stress_counts.reduce((x,y)=>x+y,0),total=v.total/N*a.stress.length;
 const metrics=[['Exact setting',v.accuracy,v.correct+' / '+v.total],['Right family',v.family,'GPT, Claude or Gemini'],['Cosine baseline',a.cosine.accuracy,a.cosine.correct+' / '+v.total],['Unknown accepted',bad/total,bad+' / '+total+' · lower is better']];
 $('cards').innerHTML=metrics.map(([label,x,note])=>'<article>'+label+'<strong>'+pct(x)+'</strong><small>'+note+'</small></article>').join('');
 $('note').textContent='Each setting contributes '+v.total/N+' episodes. Accepted means MIRA returned a match, right or wrong.';
 $('rows').innerHTML=v.recall.map((x,i)=>'<tr><td>'+d.labels[i]+'</td><td><i style="width:'+pct(x)+'"></i></td><td>'+pct(x)+'</td><td>'+pct(s.by_source[i])+'</td><td>'+pct(a.cosine.recall[i])+'</td></tr>').join('');
 $('risk').textContent='MIRA accepted '+s.accepted+' of '+s.total+' known cases ('+pct(s.coverage)+'). It got '+s.correct+' of those right. It also accepted '+bad+' unfamiliar cases. The test used '+d.labels.slice(N).join(', ')+'.';
 $('control').textContent='Four-reply control · With reference answers to different questions, accuracy fell to '+pct(d.mismatch)+'. The matching question is part of the evidence.';
 document.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',Number(b.textContent)===n));
}
$('study').onchange=render;
document.querySelectorAll('button').forEach(b=>b.onclick=()=>{n=Number(b.textContent);render()});
render();
</script></html>"""


def main():
    data={}
    for k in ["ground","psych"]:
        r=file(ROOT/f"reports/pilot11-{k}.json")
        s=file(ROOT/f"reports/pilot11-{k}-sensitivity.json")["sensitivity"]["unmatched4"]
        data[k]=dict(labels=r["labels"],main=r["main"],mismatch=s["correct"]/s["total"])
    page=HTML.replace("DATASET",json.dumps(data).replace("<",r"\u003c"))
    (ROOT/"reports/pilot11.html").write_text(page,encoding="utf8")


if __name__=="__main__":
    main()
