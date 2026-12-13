"""Build static UI without any analytics or network resources."""
import json,hashlib
from pathlib import Path
from rescore import verify
D=Path(__file__).resolve().parent
ROOT=D.parent
TITLES={
    'door':('扶稳灯笼，打开小门','Hold the lantern and open its door'),
    'transfer':('双臂传递方块，放进白筐','Pass the cube into the white tray'),
    'ring':('把圆环套到中间的木桩上','Put the ring on the center peg'),
    'insert':('把工具放回工具箱空槽','Insert the missing tool'),
    'remove':('从工具箱中取出中间的小工具','Take out the small middle tool'),
    'unclip':('把电源线从线夹里取出','Pull the cable out of its holder'),
    'basket':('把眼药水放进筐里','Put the bottle in the basket'),
    'shelf':('把眼药水放到架子上','Place the bottle on the shelf'),
    'stack':('把彩色积木叠起来','Stack the colored blocks'),
    'fold':('折好棕色茶巾','Fold the tea towel'),
    'candle':('放入蜡烛，再关上门','Put the candle inside and close the door')
}
NAMES={'pi0.5':'π0.5','pi0':'π0','grootn1.7':'GR00T N1.7','smolvla':'SmolVLA','act':'ACT','diffusion':'Diffusion Policy','molmoact2':'MolmoAct 2'}
def build():
 verify()
 q=json.loads((ROOT/'media/manifest.json').read_text())
 data=json.loads((ROOT/'results/forecasts.json').read_text())
 ref={s['key']:s for s in data};quiz=[]
 for pair in q:
  assert len({e['task'] for e in pair})==len({e['policy'] for e in pair})==1
  task=pair[0]['task'];items=[]
  for r in pair:
   label=r['key']
   for ext,name in [('p','opening'),('q','ending')]:
    f=ROOT/'media'/(label+'-'+ext+'.mp4')
    assert hashlib.sha256(f.read_bytes()).hexdigest()==r[name]
   assert hashlib.sha256((ROOT/'media'/(label+'.jpg')).read_bytes()).hexdigest()==r['poster']
   assert all(ref[label][k]==r[k] for k in ('task','policy','outcome'))
   items.append(dict(key=label,score=ref[label]['primary'],ok=r['outcome']=='successful',n=r['length']))
  assert items[0]['score']!=items[1]['score'] and sum(e['ok'] for e in items)==1
  quiz.append(dict(task=task,label=TITLES[task],family=NAMES[r['policy']],items=items))
 assert len(quiz)==11 and len({a['task'] for a in quiz})==11
 tasks=sorted({s['task'] for s in data});policies=sorted(NAMES)
 methods=['primary','both','interleave','family']
 rows=[[tasks.index(s['task']),policies.index(s['policy']),int(s['outcome']=='successful'),*[s[m] for m in methods]] for s in data]
 payload=dict(quiz=quiz,methods=methods,tasks=tasks,policies=policies,rows=rows)
 text=(D/'site.html').read_text()
 for k,v in [('CSS',(D/'site.css').read_text()),('METRICS',(D/'metrics.js').read_text()),('APP',(D/'game.js').read_text()+'\n'+(D/'lab.js').read_text()),('DATA',json.dumps(payload,separators=(',',':'),ensure_ascii=False).replace('<','\\u003c'))]:
  assert text.count('__'+k+'__')==1
  text=text.replace('__'+k+'__',v)
 (ROOT/'index.html').write_text(text)
 print('App built',len(text.encode()),len(rows),'forecasts',len(q),'pairs')
if __name__=='__main__':build()
