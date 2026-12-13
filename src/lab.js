let key='interleave',localRows=null,reportText='',problem='',loadId=0;
function csv(rows){return 'task,policy,success,score\n'+rows.map(r=>r.join(',')).join('\n')+'\n'}
const rowsFor=k=>FT.rows.map(a=>[FT.tasks[a[0]],FT.policies[a[1]],a[2],a[3+FT.methods.indexOf(k)]]);
const fmt=x=>x===null?'—':x.toFixed(3),count=x=>x.toLocaleString('en-US'),pct=x=>x===null?'—':(100*x).toFixed(2)+'%';
function invalidate(){
 localRows=null;problem='';loadId++;reportText='';$('msg').textContent='';if(key==='upload')$('numbers').hidden=true
}
function message(){
 let msg='';
 if(problem==='header')msg=tr('请使用表头 task,policy,success,score','Use header task,policy,success,score');
 else if(problem==='classes')msg=tr('表中必须既有成功又有失败。','Provide at least one success and one failure.');
 else if(problem.startsWith('row '))msg=tr('请检查标签、0/1 结果和有限数字分数。行号 ','Check labels, 0/1 outcome and finite score on line ')+problem.slice(4);
 else if(problem)msg=tr('请用 4 MB 以内的 UTF-8 文本，含 2 至 50,000 行数据。','Use UTF-8 plain text up to 4 MB and 2–50,000 rows.');
 put('msg',msg)
}
const titles=()=>({
 interleave:tr('同任务和策略组内交错五折。相似尝试可能在两边出现。','Five interleaved folds per task and family. Similar runs may appear on both sides.'),
 primary:tr('每次把一整类任务留到测试。预测只读前三秒关节记录。','Hold out one entire task at a time. Three seconds of joint signals.'),
 both:tr('训练同时排除测试任务和测试策略家族。','Exclude the tested task and policy family together from training.'),
 family:tr('只查其他任务里该策略的成功率，根本不看动作。','Use only the family success rate on other tasks. No motion information.'),
 upload:tr('你的数据只在本页计算。过滤门槛同时作用于两个主指标。','Your data stays on this page. Both headline metrics use the same eligible subset.')
});
function lab(){
 for(const e of qs('[data-key]'))e.setAttribute('aria-pressed',String(e.dataset.key===key));
 $('inbox').hidden=key!=='upload';put('design',titles()[key]);message();
 const rr=key==='upload'?localRows:rowsFor(key);$('numbers').hidden=!rr;if(!rr)return;
 const min=+$('min').value;
 const s=Study.compare(rr,min),p=s.pool,all=s.all;
 put('pooled',fmt(p.score));put('matched',fmt(s.matched));put('ratio',pct(s.share));
 put('pNote',count(p.n)+tr(' 条可比记录',' eligible trials'));put('mNote',s.count+' / '+s.group.length+tr(' 组达标',' eligible groups'));
 put('rNote',count(s.total)+' / '+count(p.pairs)+tr(' 对',' pairs'));
 $('pairLine').style.setProperty('--prop',pct(s.share??0));
 let desc=tr('没有一组合格。确认正反例数量，缺少对照时不能判断组内表现。','No eligible group. Check class counts. Within-group ranking needs both outcomes.');
 if(s.count)desc=tr('只比较同任务、同策略家族的成败配对，按配对数加权得到 '+fmt(s.weighted)+'。'+(s.cross===null?'没有跨组配对。':'跨组比较得到 '+fmt(s.cross)+'。'),
 'Weighting within-group rankings by pair count yields '+fmt(s.weighted)+'. '+(s.cross===null?'There are no cross-group pairs.':'Across groups alone the AUC is '+fmt(s.cross)+'.'));
 put('interpret',desc);
 put('math',tr('AUC 反映排序。0.5 对应随机排序的期望，1 表示每次成功都排在失败前。它与正确率、可节省的工时是不同指标。','AUC measures ranking. Random order averages 0.5. At 1.0 every success ranks above every failure. It is distinct from accuracy and hours saved.'));
 put('coverage',tr('过滤前共 '+count(all.n)+' 条，混合 AUC 为 '+fmt(all.score)+'。下列每组至少有 '+min+' 次成功和 '+min+' 次其他结果才计入两个主指标。若分数来自不同模型，跨组刻度可能不一致。','Before filtering, '+count(all.n)+' runs yield pooled AUC '+fmt(all.score)+'. Both headline scores require at least '+min+' of each class per group. Scores from different models may not share a scale.'));
 const limit=200;
 put('cellsCaption',tr('组别明细 · 未达标标为 —','Groups · Below threshold shown as —')+(s.group.length>limit?tr('，只显示前 200 组',' · first 200 shown'):''));
 $('cells').replaceChildren(...s.group.slice(0,limit).map(x=>{
  const z=document.createElement('tr');for(const v of [x.task,x.policy,x.pos,x.neg,x.ok?fmt(x.score):'—'])z.append(tag('td',v));return z
 }));
 reportText=['First Three / '+(key==='upload'?'local input':key),$('design').textContent,
  'min_per_class = '+min,'rows_total = '+all.n,'pooled_all = '+fmt(all.score),
  'rows_eligible = '+p.n,'positive_eligible = '+p.pos,'negative_eligible = '+p.neg,
  'groups_eligible = '+s.count+' / '+s.group.length,'pooled_eligible = '+fmt(p.score),
  'macro_within = '+fmt(s.matched),'pair_weighted_within = '+fmt(s.weighted),
  'within_pairs = '+s.total,'all_eligible_pairs = '+p.pairs,'cross_group_AUC = '+fmt(s.cross),
  $('coverage').textContent,$('math').textContent,
  'Diagnostic only. No identities, task labels or raw scores included.'].join('\n');
}
function apply(){
 invalidate();
 try{localRows=Study.parse($('csv').value)}catch(e){problem=e.message}lab()
}
$('file').onchange=async e=>{
 const f=e.target.files[0];if(!f)return;
 invalidate();$('csv').value='';e.target.value='';const id=loadId;
 try{
  if(f.size>4000000)throw Error('size');
  const s=new TextDecoder('utf-8',{fatal:true}).decode(await f.arrayBuffer());if(loadId!==id)return;
  $('csv').value=s;apply();
 }catch(e){if(loadId===id){problem='size';lab()}}
};
$('csv').oninput=invalidate;$('fileBtn').onclick=()=>$('file').click();$('apply').onclick=apply;
$('clear').onclick=()=>{invalidate();$('csv').value='';$('file').value='';lab()};
$('example').onclick=()=>{$('csv').value=csv(rowsFor('interleave'));apply()};
$('csv').placeholder='task,policy,success,score\nDrawer,Model A,1,0.74\nDrawer,Model A,0,0.29';
$('min').onchange=lab;$('save').onclick=()=>{if(reportText)download(new Blob([reportText],{type:'text/plain;charset=utf-8'}),'first-three-summary.txt')};
$('template').onclick=()=>download(new Blob([csv(rowsFor(key==='upload'?'interleave':key))],{type:'text/csv'}),'first-three-example.csv');
for(const e of qs('[data-key]'))e.onclick=()=>{key=e.dataset.key;lab()};
function show(dest){
 tab=dest;const quiz=tab==='play';if(!quiz&&isLive)stop();
 $('play').hidden=!quiz;$('lab').hidden=quiz;$('keys').hidden=!quiz;
 $('quiz').classList.toggle('active',quiz);$('audit').classList.toggle('active',!quiz);
 links();ui();lab();window.scrollTo(0,0)
}
$('home').onclick=e=>{e.preventDefault();show('play')};$('quiz').onclick=()=>show('play');$('audit').onclick=$('explain').onclick=()=>show('lab');
$('lang').onclick=()=>{chinese=!chinese;links();ui();lab()};
start();show(location.hash.includes('lab')?'lab':'play');
