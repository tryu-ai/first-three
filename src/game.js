'use strict';
const $=id=>document.getElementById(id),qs=s=>[...document.querySelectorAll(s)],put=(k,v)=>$(k).textContent=v;
const tag=(name,s,c='')=>{let v=document.createElement(name);v.textContent=s;v.className=c;return v};
let chinese=(location.hash.includes('zh')||(!location.hash.includes('en')&&/^zh/i.test(navigator.language)));
const tr=(a,b)=>chinese?a:b;
const players=qs('video'),panels=qs('.panel'),choices=qs('.pick'),speeds=qs('.speed');
qs('[data-z]').forEach(e=>e.dataset.e=e.textContent);
function links(){qs('[data-z]').forEach(e=>e.textContent=tr(e.dataset.z,e.dataset.e));
 document.documentElement.lang=tr('zh','en');put('lang',tr('EN','中文'));
 document.title=tr('前三秒 · 机器人盲测','First Three · Robot replay challenge')}
function download(blob,name){const url=URL.createObjectURL(blob),a=document.createElement('a');
 a.href=url;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),4000)}
const shuffle=a=>{for(let i=a.length-1;i>0;i--){let j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a};
let deck=[],played=[],turn=0,phase='p',token=0,isLive=false,mode='ready',done=false,tab='play';
const pair=()=>deck[turn].items,selected=()=>played[turn],side=i=>i?'B':'A',num=n=>String(n).padStart(2,'0');
function start(){
 const order=shuffle(FT.quiz.filter(c=>c.task!=='transfer').slice());
 order.unshift(FT.quiz.find(c=>c.task==='transfer'));
 deck=order.map(c=>({...c,items:shuffle(c.items.slice())}));
 played=[];turn=0;done=false;load('p');ui()
}
function load(key){
 token++;phase=key;mode='ready';isLive=false;
 players.forEach((el,i)=>{
  el.pause();el.muted=true;el.playbackRate=1;
  if(key==='p')el.poster='media/'+pair()[i].key+'.jpg';else el.removeAttribute('poster');
  el.src='media/'+pair()[i].key+'-'+phase+'.mp4';el.load()
 })
}
function stop(){
 token++;players.forEach(el=>el.pause());isLive=false;
 if(mode==='playing')mode='paused'
}
async function watch(key){
 if(key==='q'&&!selected())return;
 if(isLive&&phase===key){stop();ui();return}
 const cont=mode==='paused'&&phase===key;
 if(phase!==key)load(key);
 const gen=++token;mode='playing';isLive=true;
 try{
  if(!cont)players.forEach(el=>{el.currentTime=0});
  const begun=players.map(el=>el.play());
  ui();await Promise.all(begun)
 }catch(err){
  if(gen!==token)return;
  stop();mode='error';ui();return
 }
 if(gen!==token)return;
 const sync=()=>{
  if(gen!==token||!isLive)return;
  if(players.every(el=>el.ended)){
   isLive=false;mode='ended';ui();return
  }
  if(!players.some(el=>el.ended||el.seeking)){
   let a=players[0],b=players[1];
   if(Math.abs(a.currentTime-b.currentTime)>.13){
    let first=a.currentTime>b.currentTime?a:b;
    first.currentTime=Math.min(a.currentTime,b.currentTime)
   }
  }
  requestAnimationFrame(sync)
 };
 requestAnimationFrame(sync)
}
players.forEach(v=>v.onclick=()=>watch(phase));
players.forEach(v=>v.addEventListener('error',()=>{if(v.error){stop();mode='error';ui()}}));
function choose(i){
 if(selected()||tab!=='play')return;
 const p=pair(),correct=p.findIndex(r=>r.ok),model=p[0].score>p[1].score?0:1;
 played.push({i,correct,model,hit:i===correct,modelHit:model===correct});
 stop();watch('q')
}
function advance(){
 if(!selected())return;
 stop();
 if(turn+1===deck.length){done=true;ui();$('result').scrollIntoView({block:'center'});return}
 turn++;load('p');ui();if(window.innerWidth<760)$('track').scrollIntoView({block:'start'})
}
function score(){return [played.filter(e=>e.hit).length,played.filter(e=>e.modelHit).length]}
function ui(){
 $('watch').classList.toggle('start',!selected()&&mode==='ready');
 const seen=selected(),[hits,model]=score(),c=deck[turn];if(!c)return;
 put('hits',hits);put('answered',played.length);put('idx',num(turn+1)+' / '+deck.length);
 put('goal',c.label[chinese?0:1]);put('family',c.family);
 $('track').replaceChildren(...deck.map((_,n)=>tag('i','',played[n]?(played[n].hit?'win':'lose'):turn===n?'on':'')));
 for(let i=0;i<2;i++){
  const r=pair()[i];speeds[i].textContent=phase==='q'?tr('后续 ','Rest ')+((r.n-60)/100).toFixed(1)+'×':'';
  panels[i].className='panel'+(seen?(r.ok?' win':' lose'):'');
  choices[i].disabled=Boolean(seen);
  choices[i].textContent=seen?((r.ok?tr('成功','Success'):tr('失败','Failure'))+(seen.i===i?tr(' · 你的选择',' · You'):'')+(seen.model===i?tr(' · 模型',' · Model'):'')):
     tr('选 '+side(i),'Pick '+side(i))
 }
 function label(key,z,e){return phase===key&&isLive?tr('暂停','Pause'):phase===key&&mode==='paused'?tr('继续','Resume'):tr(z,e)}
 put('watch',label('p',mode==='ready'||phase==='q'?'▶ 播放三秒':'↻ 重看开头',mode==='ready'||phase==='q'?'▶ Watch 3s':'↻ Replay start'));
 $('suffix').hidden=!seen;put('suffix',label('q','↻ 重看后续','↻ Replay rest'));
 $('next').hidden=!seen||done;put('next',turn===deck.length-1?tr('看成绩 →','Results →'):tr('下一组 →','Next pair →'));
 put('state',mode==='error'?tr('播放受阻，请点重播并检查视频文件。','Cannot play. Check the files and press Replay.'):seen?
  (seen.hit?tr('你猜对了','Correct'):tr('这次没猜中','Missed this one'))+' · '+tr('模型选了 ','Model picked ')+side(seen.model):
  isLive?tr('两段开头均为原速','Both at normal speed'):mode==='ended'?tr('现在选 A 或 B','Now pick A or B'):tr('播放后选 A 或 B，可重看','Watch, then pick A or B. Replays allowed.'));
 put('hint',seen?tr('后续画面分别压缩至 5 秒，按原记录判分。','Each ending fills 5 seconds at a different speed. Outcomes use the source labels.')+'  '+pair().map((r,i)=>side(i)+' · '+r.key).join('    /    '):
   tr('你看录像。模型只看关节读数和指令，不看画面。测验只作体验。','You see video. The model sees only joint readings and commands. This quiz is for fun.'));
 $('result').hidden=!done;
 if(done){
  put('final',tr('你答对了 '+hits+' / '+deck.length,'You got '+hits+' / '+deck.length));
  put('compare',tr('关节模型答对 '+model+' 道。两边输入不同，不能直接推断谁更强。','The joint model got '+model+' right. Different inputs preclude a fair contest.'));
  $('list').replaceChildren(...deck.map((x,i)=>tag('span',(played[i].hit?'✓ ':'× ')+x.label[chinese?0:1],played[i].hit?'win':'lose')))
 }
}
function saveCard(){
 const el=document.createElement('canvas');el.width=1200;el.height=720;const c=el.getContext('2d');
 const txt=(s,x,y,sz,col='#f3f6f3')=>{c.font='bold '+sz+'px -apple-system,Helvetica,Arial,sans-serif';c.fillStyle=col;c.fillText(s,x,y,1060)};
 c.fillStyle='#11181a';c.fillRect(0,0,1200,720);txt('FIRST THREE    /    REAL ROBOT REPLAY',66,83,30,'#cbff57');
 txt(tr('只看开头三秒，猜哪次能成功','Only three seconds to pick the winner'),64,195,65);
 txt(score()[0]+' / '+deck.length,60,423,210,'#cbff57');
 played.forEach((v,i)=>{c.fillStyle=v.hit?'#cbff57':'#fa9979';c.fillRect(68+97*i,491,83,19)});
 txt(tr('11 道真实机器人盲测  ·  仅供体验  ·  成绩未经认证','11 real robot pairs    /    For fun    /    Self-reported result'),68,594,33);
 txt('ArmnetBench v0.1   /   Independent replay   /   AI-assisted',68,655,28,'#b0bfc0');
 el.toBlob(b=>{if(b)download(b,'first-three.png')})
}
$('card').onclick=saveCard;$('watch').onclick=()=>watch('p');$('suffix').onclick=()=>watch('q');$('next').onclick=advance;
choices.forEach((e,i)=>e.onclick=()=>choose(i));$('restart').onclick=()=>{start();window.scrollTo(0,0)};
window.addEventListener('keydown',e=>{
 if(e.repeat||tab!=='play'||e.ctrlKey||e.metaKey||e.altKey||e.target.matches('input,textarea,select,summary'))return;
 if(e.code==='Space'&&e.target.tagName!=='BUTTON'){e.preventDefault();watch('p')}
 if(e.key.toLowerCase()==='a')choose(0);if(e.key.toLowerCase()==='b')choose(1)
});
document.addEventListener('visibilitychange',()=>{if(document.hidden&&isLive){stop();ui()}});
