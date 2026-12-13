"""Map released episode annotations to neutral short codes. Never read reward or terminal fields."""
import json
from pathlib import Path
from collections import defaultdict
import pyarrow.parquet as pq
from fetch import MANIFEST
TASKS={
    'colourful ring':'ring','colouful blocks':'stack','missing tool':'insert','middle tool':'remove',
    'on the shelf':'shelf','drops into':'basket','Displayport':'clip','power cable':'unclip',
    'pink lamp':'door','between your arms':'transfer','tea towel':'fold','candle':'candle'}
def episodes(root):
    rows=[]
    for i,repo in enumerate(MANIFEST):
        info=json.loads((root/repo/'meta/info.json').read_text())
        assert info['fps']==20 and info['features']['action']['names']==info['features']['observation.state']['names']
        video='videos/observation.images.top/'
        table=pq.read_table(root/repo/'meta/episodes/chunk-000/file-000.parquet',columns=['episode_index','tasks','length','success','policy_type','policy_repo_id','success_class','data/file_index','data/chunk_index']+[video+k for k in ('file_index','chunk_index','from_timestamp','to_timestamp')]).to_pylist()
        for ep in sorted(table,key=lambda r:r['episode_index']):
            if ep['policy_type']=='teleoperated':continue
            assert len(ep['tasks'])==1 and ep['data/chunk_index']==0
            task,=[v for k,v in TASKS.items() if k in ep['tasks'][0]]
            assert int(ep['success_class']=='successful')==ep['success']
            assert ep['length']>=60
            start=round(ep[video+'from_timestamp']*20)
            assert abs(start+ep['length']-ep[video+'to_timestamp']*20)<.05
            rows.append(dict(key=f"{i+1}-{ep['episode_index']:04d}",repo=repo,task=task,policy=ep['policy_type'],checkpoint=ep['policy_repo_id'],outcome=ep['success_class'],episode=ep['episode_index'],file=ep['data/file_index'],length=ep['length'],camera='videos/observation.images.top/chunk-%03d/file-%03d.mp4'%(ep[video+'chunk_index'],ep[video+'file_index']),start=start))
    assert len(rows)==3118 and len({r['task'] for r in rows})==12
    return rows
