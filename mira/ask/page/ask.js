// Browser copy of screen973.features and decide.answer. Checked against Python by tests/test_ask974.py.
(function(root){
const TOP=355,TWIN={"gpt-6.1-sol":"gpt-6-astra"};
const company=m=>m.match(/[a-z]+/)[0];
function numbers(text){
  let best=[],run=[];
  for(const t of [...(text.match(/\d+|[A-Za-z]/g)||[]),"x"]){
    const n=/^\d/.test(t)?Number(t):0;
    if(n>=1&&n<=TOP)run.push(n);else{if(run.length>best.length)best=run;run=[]}
  }
  return best;
}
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
  out.push(new Set(a).size/n);return out;
}
function score(lists,model){
  const total=model.bias.map(()=>0);
  for(const a of lists)features(a.slice(0,300)).concat(1).forEach((f,i)=>{const w=model.weights[i]||model.bias;for(let j=0;j<total.length;j++)total[j]+=f*w[j]/lists.length});
  const out={};model.models.forEach((m,j)=>{m=TWIN[m]||m;out[m]=Math.max(out[m]??-1e9,total[j])});return out;
}
const median=v=>{v=[...v].sort((a,b)=>a-b);const n=v.length;return(v[n-1>>1]+v[n>>1])/2};
function lag1(a){
  const x=a.slice(0,-1),y=a.slice(1),n=x.length,mx=x.reduce((p,q)=>p+q,0)/n,my=y.reduce((p,q)=>p+q,0)/n;let xy=0,xx=0,yy=0;
  for(let i=0;i<n;i++){xy+=(x[i]-mx)*(y[i]-my);xx+=(x[i]-mx)**2;yy+=(y[i]-my)**2}
  return xy/Math.sqrt(xx*yy);
}
// True when the lists look like a random number generator.
function machine(lists){const r=median(lists.map(a=>1-new Set(a).size/a.length));return median(lists.map(lag1))>-.17&&(r>=.27||r<=.005)}
function answer(s,cut,listed){
  const names=Object.keys(s).sort((a,b)=>s[b]-s[a]),ours=names.filter(m=>listed.has(m)),other=names.find(m=>!listed.has(m));
  const first=company(names[0]),rival=names.find(m=>company(m)!==first),close=ours.filter(m=>s[m]>=s[ours[0]]-cut.gap);
  if(s[ours[0]]-s[other]>=cut.margin&&new Set(close.map(company)).size===1&&close.length<=3)return{kind:close.length===1?"exact":"short list",names:close};
  if(ours.some(m=>company(m)===first)&&s[names[0]]-s[rival]>=cut.rival)return{kind:"company",names:[first]};
  return{kind:"unknown",names:[]};
}
const api={numbers,features,score,answer,company,machine};
if(typeof module!=="undefined")module.exports=api;else root.Ask=api;
})(typeof self!=="undefined"?self:this);
