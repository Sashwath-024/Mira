// Browser copy of screen973.features and decide975. Checked against Python by tests/test_ask975.py.
(function(root){
const TOP=355;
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
  return total;
}
// How far the scores sit on model i's side of its closest rival, less how oddly they are spread.
function typical(s,table,i,rival,spread){
  let lu=0,uu=0,least=Infinity,n=0;const usual=table[i].map(v=>table[i][i]-v),lead=s.map(v=>s[i]-v);
  s.forEach((_,j)=>{if(j===i)return;n++;lu+=lead[j]*usual[j];uu+=usual[j]**2;if(rival(j))least=Math.min(least,lead[j]/usual[j])});
  const along=lu/uu;let odd=0;s.forEach((_,j)=>{if(j!==i)odd+=(lead[j]-along*usual[j])**2});
  return least-spread*Math.sqrt((odd/n)/(uu/n));
}
function answer(s,model,lists){
  const {models,table,rule}=model,cut=model.cuts[lists],listed=new Set(model.listed),co=models.map(company);
  const top=ok=>s.reduce((b,v,j)=>ok(j)&&(b<0||v>s[b])?j:b,-1),made=j=>co[j]==="random";
  const lead=s[top(made)]-s[top(j=>!made(j))];
  if(lead>=rule.random)return{kind:"random",names:[]};
  if(lead<0){
    const i=top(j=>listed.has(models[j])),f=top(j=>!made(j));
    const close=s.map((_,j)=>j).filter(j=>listed.has(models[j])&&(j===i||s[i]-s[j]<rule.gap||s[i]-s[j]<rule.ratio*(table[i][i]-table[i][j]))).sort((a,b)=>s[b]-s[a]);
    if(typical(s,table,i,j=>!listed.has(models[j]),rule.spread)>=cut.name&&new Set(close.map(j=>co[j])).size===1){
      if(close.length<=rule.most)return{kind:close.length===1?"exact":"short list",names:close.map(j=>models[j])};
      return{kind:"company",names:[co[i]]};
    }
    if(model.listed.some(m=>company(m)===co[f])&&typical(s,table,f,j=>co[j]!==co[f],rule.spread)>=cut.company)return{kind:"company",names:[co[f]]};
  }
  return{kind:"unknown",names:[]};
}
const api={numbers,features,score,answer,company};
if(typeof module!=="undefined")module.exports=api;else root.Ask=api;
})(typeof self!=="undefined"?self:this);
