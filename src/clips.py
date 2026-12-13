"""Render licensed overhead excerpts for the quiz with frame-exact boundaries."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json,argparse,subprocess,hashlib
from videos import CAMERAS
def inspect(path):
    p=subprocess.run(['ffprobe','-v','error','-show_entries','stream=width,height,codec_name,avg_frame_rate,start_time,duration,nb_frames','-of','json',str(path)],check=True,capture_output=True)
    stream,=json.loads(p.stdout)['streams']
    assert stream['avg_frame_rate']=='20/1' and stream['start_time']=='0.000000'
    return int(stream['nb_frames'])
def export(file,out,start,available,desired):
    assert available>=desired>0
    # Decode only the requested range. Timestamps are exact multiples of 1/20 s.
    filters=f"trim=end_frame={available},select='eq(n,round(selected_n*{available-1}/{desired-1}))',setpts=N/(20*TB),scale=640:360:flags=lanczos,setsar=1"
    label=Path(__file__).with_name('credit.png')
    graph='[0:v]'+filters+'[base];[base][1:v]overlay=x=W-w-6:y=H-h-6:format=auto,format=yuv420p[out]'
    args=['ffmpeg','-v','error','-nostdin','-y','-threads','2','-ss',str(start/20),'-i',str(file),'-i',str(label),'-an','-sn','-dn','-filter_complex_threads','1','-filter_complex',graph,'-map','[out]','-frames:v',str(desired),'-map_metadata','-1','-metadata','comment=Edited ArmnetBench v0.1 excerpt. See NOTICE for changes and source.','-c:v','libx264','-threads','2','-crf','23','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart',str(out)]
    subprocess.run(args,check=True)
    if inspect(out)!=desired:raise ValueError('Unexpected number of frames in '+str(out))
    return hashlib.sha256(out.read_bytes()).hexdigest()
def task(job):
    v,src,dst=job
    file=src/(v['task']+'.mp4');cam=CAMERAS[v['task']]
    with file.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==cam['sha256']
    count=inspect(file);pairs=[]
    for r in v['examples']:
        key=r['key'];n=r['length'];offset=r['start']
        assert r['camera']==cam['key'] and r['repo']==cam['repo'] and 0<=offset<=count-n and n>=160
        res={k:r[k] for k in ('key','task','policy','outcome','episode','start','length')}
        res['opening']=export(file,dst/(key+'-p.mp4'),offset,60,60)
        res['ending']=export(file,dst/(key+'-q.mp4'),offset+60,n-60,100)
        jpg=dst/(key+'.jpg')
        subprocess.run(['ffmpeg','-v','error','-y','-nostdin','-i',str(dst/(key+'-p.mp4')),'-map_metadata','-1','-frames:v','1','-q:v','3',str(jpg)],check=True)
        res['poster']=hashlib.sha256(jpg.read_bytes()).hexdigest()
        pairs.append(res)
    assert {q['outcome'] for q in pairs}=={'failure','successful'}
    print(v['task'],'rendered',flush=True)
    return pairs
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('selection',type=Path);ap.add_argument('cameras',type=Path);ap.add_argument('out',type=Path)
    a=ap.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    q=json.loads(a.selection.read_text())
    with ThreadPoolExecutor(2) as pool:
        pairs=list(pool.map(task,[(r,a.cameras,a.out) for r in q]))
    (a.out/'manifest.json').write_text(json.dumps(pairs,indent=2,sort_keys=True)+'\n')
