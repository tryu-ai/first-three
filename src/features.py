"""Feature construction accepts 60 prefix frames only. One predictor row per scored episode."""
from collections import defaultdict
from pathlib import Path
import numpy as np
import pyarrow.parquet as pq
from episodes import episodes
def signals(table,arms):
    raw=[]
    for key in ('observation.state','action'):
        col=table[key].combine_chunks()
        assert len(col)==table.num_rows and col.null_count==0
        assert np.all(np.diff(col.offsets.to_numpy())==6*arms)
        col=col.flatten().to_numpy().reshape(-1,arms,6)
        raw.append(col)
    return np.stack(raw,axis=1)
def read(root):
    rows=episodes(root)
    by=defaultdict(list)
    for i,e in enumerate(rows):by[e['repo'],e['file']].append((i,e))
    prefix=[None]*len(rows)
    for (name,k),group in by.items():
        fn=root/name/f'data/chunk-000/file-{k:03}.parquet'
        df=pq.read_table(fn,columns=['episode_index','frame_index','observation.state','action'])
        episodes_in_file=df['episode_index'].to_numpy()
        frame=df['frame_index'].to_numpy()
        joint=signals(df,2 if 'bimanual' in name else 1)
        for i,e in group:
            pos=np.where(episodes_in_file==e['episode'])[0]
            if len(pos)!=e['length'] or not np.array_equal(frame[pos],np.arange(len(pos))):
                raise ValueError('Incomplete or misaligned series '+e['key'])
            z=joint[pos[:60]].astype(np.float64)
            if not np.isfinite(z).all():raise ValueError('Non-finite prefix '+e['key'])
            prefix[i]=z
    assert all(x is not None and len(x)==60 for x in prefix)
    return rows,prefix
def make(x,n=60):
    # x is [frames, state+action, arms, six joints]. Pool arms after time summaries.
    assert n in (1,20,60) and x.shape[0]>=n
    if n==1:return x[0].mean(axis=1).ravel()
    a=x[:n].copy()
    v=np.concatenate([a,(a[:,1:2]-a[:,0:1])],axis=1)
    d=np.diff(v,axis=0);speed=np.abs(d)
    flip=((d[1:]*d[:-1])<0).mean(axis=0)
    z=np.stack([v[0],v[-1],v.mean(axis=0),v.std(axis=0),np.ptp(v,axis=0),
        v[-1]-v[0],speed.sum(axis=0),speed.mean(axis=0),speed.max(axis=0),
        speed.std(axis=0),flip,np.abs(np.diff(d,axis=0)).mean(axis=0)])
    return z.mean(axis=2).ravel()
def matrices(prefix):
    return {n:np.stack([make(z,n) for z in prefix]) for n in (1,20,60)}
