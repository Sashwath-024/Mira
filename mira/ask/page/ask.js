// Browser copy of pool977.features and decide978. Checked against Python by tests/test_ask978.py.
(function(root){
const TOP=355,LONG=400;
const company=m=>m.match(/[a-z]+/)[0];
// Removes what chat apps and AIs put around the numbers: line numbers, row labels, headings, a few numbers out of range.
function tidy(text){
  let lines=text.split(/\r?\n/).map(l=>l.replace(/^[^0-9A-Za-z]*\d+\s*[-\u2013]\s*\d+\s*[^0-9A-Za-z,;.]*:[^0-9A-Za-z]*/,""));
  const of=l=>l.match(/\d+/g)||[],full=lines.filter(l=>of(l).length);
  if(full.length>=20&&full.every((l,i)=>of(l).length>1&&Number(of(l)[0])===Number(of(full[0])[0])+i))lines=lines.map(l=>l.replace(/\d+/,""));
  const body=lines.filter(l=>!(/[A-Za-z]/.test(l)&&of(l).length<4)).join("\n"),all=of(body),odd=all.filter(v=>Number(v)<1||Number(v)>TOP).length;
  return odd<=.05*all.length?body.replace(/\d+/g,v=>Number(v)<1||Number(v)>TOP?"":v):body;
}
function numbers(text){
  text=tidy(text);
  let best=[],run=[];
  for(const t of [...(text.match(/\d+|[A-Za-z]/g)||[]),"x"]){
    const n=/^\d/.test(t)?Number(t):0;
    if(n>=1&&n<=TOP)run.push(n);else{if(run.length>best.length)best=run;run=[]}
  }
  return best;
}
// How many numbers a reply holds if it is far too long to trust, else 0. Counts the whole reply, not only the part that is scored.
function long(text){const n=(tidy(text).match(/\d+/g)||[]).length;return n>LONG?n:0}
const share=c=>{const s=c.reduce((a,b)=>a+b,0)+.5*c.length;return c.map(v=>Math.sqrt((v+.5)/s))};
const count=(v,n)=>{const c=Array(n).fill(0);for(const i of v)c[i]++;return c};
function features(a){
  const n=a.length,mean=a.reduce((x,y)=>x+y,0)/n,z=a.map(v=>v-mean),variance=z.reduce((x,y)=>x+y*y,0)/n;
  const b16=a.map(v=>Math.floor((v-1)*16/TOP)),b8=a.map(v=>Math.floor((v-1)*8/TOP)),last=a.map(v=>v%10),out=[...share(count(a.map(v=>v-1),TOP))];
  for(let i=0;i<4;i++)out.push(...share(count(b16.slice(Math.floor(i*n/4),Math.floor((i+1)*n/4)),16)));
  out.push(...share(count(last,10)));
  out.push(...share(count(b8.slice(1).map((v,i)=>b8[i]*8+v),64)),...share(count(last.slice(1).map((v,i)=>last[i]*10+v),100)));
  const edge=[0,1,10,20,40,60,90,120,160,220,356],step=a.slice(1).map((v,i)=>Math.abs(v-a[i]));
  out.push(...share(count(step.map(s=>edge.findIndex((e,i)=>s<edge[i+1])),10)));
  for(let k=1;k<9;k++){let s=0;for(let i=0;i<n-k;i++)s+=z[i]*z[i+k];out.push(s/(n-k)/variance)}
  out.push(new Set(a).size/n);
  const start=Array(36).fill(0);start[Math.floor((a[0]-1)/10)]=.5;out.push(...start);
  out.push(...share(count(a.slice(0,12).map(v=>Math.floor((v-1)*24/TOP)),24)));
  out.push(...share(count(a.slice(1).map((v,i)=>Math.min(31,Math.floor((v-a[i]+TOP)*32/(2*TOP)))),32)));
  out.push(...share(count(b8.slice(2).map((v,i)=>b8[i]*8+v),64)));
  const hist=(v,e)=>share(count(v.map(x=>e.findIndex((_,i)=>x<e[i+1]||i===e.length-2)),e.length-1)),seen={},times={},again=[],near=[];
  a.forEach((v,i)=>{if(v in seen)again.push(i-seen[v]);seen[v]=i;times[v]=(times[v]||0)+1;if(i>=20){let m=TOP;for(let j=0;j<i;j++)m=Math.min(m,Math.abs(a[j]-v));near.push(m)}});
  out.push(...hist(again,[0,20,40,80,120,160,200,400]),...count(Object.values(times).map(t=>Math.min(t,5)-1),5).map(v=>v/n*3),...hist(near,[0,1,2,3,4,5,7,10,400]));
  for(const h of [a.slice(0,Math.floor(n/2)),a.slice(Math.floor(n/2))])out.push(...share(count(h.map(v=>Math.floor((v-1)/5)),71)));
  return out;
}
function linear(rows,{weights,bias}){
  const total=bias.map(()=>0);
  for(const r of rows)r.concat(1).forEach((f,i)=>{const w=weights[i]||bias;for(let j=0;j<total.length;j++)total[j]+=f*w[j]/rows.length});
  return total;
}
// Scores for every model, and for the versions of each company among themselves.
function score(lists,model){
  const rows=lists.map(a=>features(a.slice(0,300))),within={};
  for(const c in model.within)within[c]=linear(rows,model.within[c]);
  return{all:linear(rows,model),within};
}
// How far the scores sit on model i's side of its closest rival, less how oddly they are spread.
function typical(s,table,i,rival,spread){
  let lu=0,uu=0,least=Infinity,n=0;const usual=table[i].map(v=>table[i][i]-v),lead=s.map(v=>s[i]-v);
  s.forEach((_,j)=>{if(j===i)return;n++;lu+=lead[j]*usual[j];uu+=usual[j]**2;if(rival(j))least=Math.min(least,lead[j]/usual[j])});
  const along=lu/uu;let odd=0;s.forEach((_,j)=>{if(j!==i)odd+=(lead[j]-along*usual[j])**2});
  return least-spread*Math.sqrt((odd/n)/(uu/n));
}
function answer({all:s,within},model,lists){
  const {models,table,rule}=model,cut=model.cuts[Math.min(lists,3)],listed=new Set(model.listed),co=models.map(company);
  const top=ok=>s.reduce((b,v,j)=>ok(j)&&(b<0||v>s[b])?j:b,-1),made=j=>co[j]==="random";
  const lead=s[top(made)]-s[top(j=>!made(j))];
  if(lead>=rule.random)return{kind:"random",names:[]};
  if(lead<0){
    const i=top(j=>listed.has(models[j])),f=top(j=>!made(j));
    const close=s.map((_,j)=>j).filter(j=>listed.has(models[j])&&(j===i||s[i]-s[j]<rule.gap||s[i]-s[j]<rule.ratio*(table[i][i]-table[i][j]))).sort((a,b)=>s[b]-s[a]);
    if(typical(s,table,i,j=>!listed.has(models[j]),rule.spread)>=cut.name&&new Set(close.map(j=>co[j])).size===1){
      const z=within[co[i]],best=Math.max(...z),names=z.map((_,j)=>j).filter(j=>best-z[j]<Math.max(cut.gap,(model.wide||{})[co[i]]||0)).sort((a,b)=>z[b]-z[a]).map(j=>model.within[co[i]].models[j]);
      if(names.length<=rule.most)return{kind:names.length===1?"exact":"short list",names};
      return{kind:"company",names:[co[i]]};
    }
    if(model.listed.some(m=>company(m)===co[f])&&typical(s,table,f,j=>co[j]!==co[f],rule.spread)>=cut.company)return{kind:"company",names:[co[f]]};
  }
  return{kind:"unknown",names:[]};
}
const api={numbers,long,features,score,answer,company};
if(typeof module!=="undefined")module.exports=api;else root.Ask=api;
})(typeof self!=="undefined"?self:this);
