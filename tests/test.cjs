'use strict';
const assert=require('node:assert/strict'),{compare,parse,auc}=require('../src/metrics.js');
const rows=require('../results/forecasts.json'),diag=require('../results/diagnostics.json');
for(const [key,d] of Object.entries(diag)){
 const all=rows.map(r=>[r.task,r.policy,+(r.outcome==='successful'),r[key]]);
 const result=compare(all);
 for(const [a,b] of [[result.all.score,d.all_pool],[result.pool.score,d.eligible_pool],[result.weighted,d.weighted],[result.matched,d.matched],[result.cross,d.cross],[result.count,d.eligible_cells],[result.total,d.within_pairs],[result.pool.pairs,d.all_pairs]]){
   assert.ok(Math.abs(a-b)<1e-12,[key,a,b].join(' '))
 }
}
const head='task,policy,success,score\n';
let pair=parse(head+'A,P,1,0.5\nA,P,0,0.5');
assert.equal(auc(pair).score,.5);
assert.equal(compare(pair,1).weighted,.5);assert.equal(compare(pair,1).cross,null);
assert.equal(compare(pair,5).matched,null);
let q=parse(head+'A,P,1,.46\nA,P,0,2e-1\nB,P,0,0.70');
assert.equal(compare(q,1).matched,1);assert.equal(compare(q,1).all.score,.5);
assert.deepEqual(parse('\ufeff'+(head+'中文,π0.5,1,1\n中文,π0.5,0,0').replaceAll(',','\t').replaceAll('\n','\r\n')),[['中文','π0.5',1,1],['中文','π0.5',0,0]]);
for(const v of ['','t,z,2,.4','t,x,1,Infinity','t,x,1,0x22','t,x,1,','t,x,1,1e309','t,x,-1,0','t,x,1,".2"','=A,p,1,0','<b>,X,1,.3','t,x,1,2,3','\0,x,1,1']){
 assert.throws(()=>parse(head+v+'\nA,P,0,0'))
}
assert.throws(()=>parse('x,y,z,w\nA,B,0,0\nA,B,1,1'));
assert.throws(()=>parse(head+'A,B,1,1\n'.repeat(50001)));
assert.throws(()=>compare(pair,0));
for(let i=1;i<=125;i++){
 const all=Array.from({length:4+i},(_,j)=>['t','f',+(j%3===0),((i+1)*(j+2)%9)]);
 let n=0,w=0;
 for(const pos of all.filter(a=>a[2]))for(const neg of all.filter(a=>!a[2])){
    n++;w+=pos[3]>neg[3]?1:pos[3]===neg[3]?.5:0
 }
 assert.equal(auc(all).score,w/n)
}
console.log('12 full score tables, independent tie enumeration in 125 synthetic cases, CSV checks passed.');
