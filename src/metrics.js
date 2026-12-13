/* Pure functions. A row is [task, policy, binary strict outcome, numeric score]. */
(function(g){
"use strict";
function auc(rows){
 const a=rows.slice().sort((l,r)=>l[3]-r[3]);
 let w=0,pos=0,neg=0;
 for(let i=0;i<a.length;){
  let j=i,p=0,n=0;
  while(j<a.length&&a[i][3]===a[j][3]){if(a[j][2])p++;else n++;j++}
  w+=p*neg+.5*p*n;pos+=p;neg+=n;i=j
 }
 const t=pos*neg;return {pos,neg,n:pos+neg,pairs:t,w,score:t?w/t:null}
}
function compare(rows,min=5){
 if(!Number.isInteger(min)||min<1||min>1000)throw Error('min');
 const cells=new Map();
 for(const r of rows){
  const key=JSON.stringify(r.slice(0,2));
  if(!cells.has(key))cells.set(key,[]);
  cells.get(key).push(r)
 }
 const eligible=[],group=[];
 let total=0,weighted=0,avg=0,count=0;
 for(const rr of cells.values()){
  const m=auc(rr),ok=Math.min(m.pos,m.neg)>=min;
  group.push({...m,task:rr[0][0],policy:rr[0][1],ok});
  if(!ok)continue;
  for(const r of rr)eligible.push(r);
  total+=m.pairs;weighted+=m.w;avg+=m.score;count++;
 }
 const x=auc(eligible),cross=x.pairs-total;
 return {all:auc(rows),pool:x,count,total,weighted:total?weighted/total:null,
   cross:cross?(x.w-weighted)/cross:null,share:x.pairs?total/x.pairs:null,
   matched:count?avg/count:null,group};
}
function parse(raw){
 if(typeof raw!=='string'||raw.length>4000000)throw Error('size');
 const lines=raw.replace(/^\uFEFF/,'').replace(/\r\n?/g,'\n').replace(/\n+$/,'').split('\n');
 const sep=lines[0].includes('\t')?'\t':',';
 if(lines.shift().trim().toLowerCase().split(sep).map(x=>x.trim()).join(',')!=='task,policy,success,score')throw Error('header');
 if(lines.length<2||lines.length>50000)throw Error('size');
 const names=/^[\p{L}\p{N}][\p{L}\p{N} _+.:()\/-]{0,59}$/u;
 const rows=lines.map((l,i)=>{
  const row=l.split(sep).map(x=>x.trim());
  const [t,p,y,s]=row;
  if(row.length!==4||!names.test(t)||!names.test(p)||!/^([01])$/.test(y)||!/^[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?$/.test(s)||!Number.isFinite(+s))throw Error('row '+(i+2));
  return [t,p,+y,+s]
 });
 if(new Set(rows.map(r=>r[2])).size<2)throw Error('classes');
 return rows
}
const mod={auc,compare,parse};if(typeof module==='object'&&module.exports)module.exports=mod;else g.Study=mod;
})(globalThis);
