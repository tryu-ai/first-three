"""Frozen primary experiment. CPU only. No video or policy IDs as motion features."""
from __future__ import annotations
import argparse,hashlib,json,os,time
from pathlib import Path
from collections import defaultdict
import numpy as np
from sklearn.ensemble import ExtraTreesClassifier
from scipy.stats import rankdata
from features import read,matrices
from fetch import fetch
BASE=Path(__file__).resolve().parents[1]
SEED=20261214
def arr(rows,k):return np.array([r[k] for r in rows])
def strat(t,p):return np.array([a+'|'+b for a,b in zip(t,p)])
def groups(labels):
    return {k:np.flatnonzero(labels==k) for k in sorted(set(labels))}
def folds(t,p,split):
    both=strat(t,p)
    if split in ('task','policy','both'):
        for k in sorted(set({'task':t,'policy':p,'both':both}[split])):
            if split=='task':test=t==k;train=~test
            if split=='policy':test=p==k;train=~test
            if split=='both':
                a,b=k.split('|');test=(t==a)&(p==b);train=(t!=a)&(p!=b)
            yield np.flatnonzero(train),np.flatnonzero(test)
    elif split=='interleave':
        keys=np.full(len(t),-1,dtype=int)
        for v in groups(both).values():keys[v]=np.arange(len(v))%5
        for i in range(5):yield np.flatnonzero(keys!=i),np.flatnonzero(keys==i)
    else:raise ValueError(split)
def forecast(x,y,t,p,mode='task',family_prior=False):
    pred=np.full(len(y),np.nan)
    for train,test in folds(t,p,mode):
        assert not np.intersect1d(train,test).size and np.all(np.isnan(pred[test]))
        if mode in ('task','both'):assert set(t[train]).isdisjoint(t[test])
        if mode in ('policy','both'):assert set(p[train]).isdisjoint(p[test])
        if family_prior:
            for k in set(p[test]):
                v=y[train[p[train]==k]]
                pred[test[p[test]==k]]=(int(v.sum())+1)/(len(v)+2)
            continue
        model=ExtraTreesClassifier(n_estimators=160,min_samples_leaf=5,max_features='sqrt',
            class_weight='balanced',random_state=SEED,n_jobs=3)
        model.fit(x[train],y[train]);pred[test]=model.predict_proba(x[test])[:,1]
    assert np.isfinite(pred).all()
    return pred
def auc(y,pred):
    n=y.size;a=int(y.sum());b=n-a
    if not a*b:return None
    ranks=rankdata(pred,method='average')
    return float((ranks[y==1].sum()-a*(a+1)/2)/(a*b))
def avg(v):return float(np.mean(v)) if len(v) else None
def summary(y,pred,t,p):
    out={};names=strat(t,p)
    for k,v in groups(names).items():
        a=int(y[v].sum());b=len(v)-a
        out[k]=dict(n=len(v),pos=a,neg=b,pairs=a*b,eligible=min(a,b)>=5,auc=auc(y[v],pred[v]))
    eligible=[r for r in out.values() if r['eligible']]
    pair_total=sum(r['pairs'] for r in eligible)
    tasks={}
    for k,v in groups(t).items():
        cell=[r['auc'] for name,r in out.items() if name.split('|')[0]==k and r['eligible']]
        tasks[k]=dict(n=len(v),families=len(cell),mixed=auc(y[v],pred[v]),matched=avg(cell))
    return dict(pooled=auc(y,pred),withinTasks=avg([r['mixed'] for r in tasks.values() if r['mixed'] is not None]),
        matched=avg([r['auc'] for r in eligible]),eligible=len(eligible),n=sum(r['n'] for r in eligible),
        pairs=pair_total,pairWeighted=sum(r['pairs']*r['auc'] for r in eligible)/pair_total if pair_total else None,
        nondegenerate=avg([r['auc'] for r in out.values() if r['pairs']]),
        nondegenerateCount=sum(int(r['pairs']>0) for r in out.values()),byTask=tasks,cells=out)
def heterogeneity(v):
    blocks=np.array([[r['matched']*r['families'],r['families']] for r in v['byTask'].values() if r['families']])
    rng=np.random.default_rng(SEED)
    sample=blocks[rng.integers(0,len(blocks),size=(5000,len(blocks)))].sum(axis=1)
    quantile=np.quantile(sample[:,0]/sample[:,1],[.025,.5,.975])
    jack=blocks.sum(axis=0)-blocks
    return dict(taskBlocks=len(blocks),bootstrap=quantile.tolist(),leaveOneTask=[float(jack[:,0].__truediv__(jack[:,1]).min()),float(jack[:,0].__truediv__(jack[:,1]).max())])
def compact(result):return {k:v for k,v in result.items() if k not in ('byTask','cells')}
def save(path,v):
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(v,allow_nan=False,sort_keys=True,ensure_ascii=False,indent=1)+'\n');tmp.replace(path)
def run(root,out):
    assert hashlib.sha256((BASE/'protocol.md').read_bytes()).hexdigest()=='1618941100aad7ca1ac2d0513a9f148393d7cf0af1871a4a82fadddd7176e98d'
    out.mkdir(exist_ok=True,parents=True)
    fetch(root,False)
    rows,prefix=read(root);X=matrices(prefix)
    t=arr(rows,'task');p=arr(rows,'policy');oc=arr(rows,'outcome');y=(oc=='successful').astype(int)
    assert (len(t),int(y.sum()),int((oc=='suboptimal').sum()))==(3118,724,106)
    print('features',[(k,x.shape) for k,x in X.items()],flush=True)
    result={};preds=[]
    for r in rows:preds.append({k:r[k] for k in ('key','task','policy','outcome')})
    for k,n,mode in [('primary',60,'task'),('frame',1,'task'),('second',20,'task'),('family',60,'task'),('newFamily',60,'policy'),('both',60,'both'),('interleave',60,'interleave')]+[('shuffle'+str(i),60,'task') for i in range(1214,1219)]:
        start=time.time();yt=y.copy()
        if k.startswith('shuffle'):
            rng=np.random.default_rng(int(k[-4:]))
            for v in groups(strat(t,p)).values():yt[v]=rng.permutation(yt[v])
        pr=forecast(X[n],yt,t,p,mode,k=='family')
        # Shuffled training labels never replace the true evaluation outcomes.
        scores=summary(y,pr,t,p)
        result[k]=scores if k in ['primary','frame','both'] else compact(scores)
        if k=='primary':
            result['sensitivity']=heterogeneity(scores)
            z=oc!='suboptimal'
            result['strictVsFailure']=compact(summary(y[z],pr[z],t[z],p[z]))
        for r,f in zip(preds,pr):r[k]=float(f)
        print(k,'matched %.4f pooled %.4f task %.4f n %d time %.1f'%(scores['matched'],scores['pooled'],scores['withinTasks'],scores['n'],time.time()-start),flush=True)
        save(out/'partial.json',result)
    result['liftTasks']=[k for k,r in result['primary']['byTask'].items() if r['families'] and r['matched']>result['frame']['byTask'][k]['matched']]
    save(out/'summary.json',result);save(out/'forecasts.json',preds)
    (out/'partial.json').unlink()
    print('Complete',result['sensitivity'],result['liftTasks'])
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('root',type=Path);ap.add_argument('--out',type=Path,default=BASE/'results')
    opt=ap.parse_args();run(opt.root,opt.out)
