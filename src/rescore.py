"""Independent checks of out-of-fold score table with the Python standard library."""
from pathlib import Path
from collections import defaultdict, Counter
from statistics import mean
from itertools import groupby
import json,math
HOME=Path(__file__).resolve().parents[1]
def auc(a,k):
    # Count strict wins, giving half credit for ties.
    wins=pos=neg=0
    for _,b in groupby(sorted(a,key=lambda v:v[k]),key=lambda v:v[k]):
        p=q=0
        for v in b:
            if v['outcome']=='successful':p+=1
            else:q+=1
        wins+=p*(neg+q/2)
        pos+=p;neg+=q
    return wins/(pos*neg) if pos*neg else None
def compute(data,k):
    cells=defaultdict(list)
    for r in data:cells[(r['task'],r['policy'])].append(r)
    eligible={key:vals for key,vals in cells.items() if 5<=sum(v['outcome']=='successful' for v in vals)<=len(vals)-5}
    pool=[r for group in eligible.values() for r in group]
    matched=mean(auc(v,k) for v in eligible.values())
    w=t=0
    for c in eligible.values():
        a=[v for v in c if v['outcome']=='successful'];b=[v for v in c if v['outcome']!='successful']
        w+=sum((x[k]>y[k])+.5*(x[k]==y[k]) for x in a for y in b)
        t+=len(a)*len(b)
    npos=sum(r['outcome']=='successful' for r in pool)
    nt=npos*(len(pool)-npos)
    unpaired=(auc(pool,k)*nt-w)/(nt-t)
    return dict(all_pool=auc(data,k),eligible_pool=auc(pool,k),eligible_rows=len(pool),eligible_cells=len(eligible),matched=matched,within_pairs=t,all_pairs=nt,weighted=w/t,cross=unpaired)
def verify(base=HOME):
    data=json.loads((base/'results/forecasts.json').read_text())
    ref=json.loads((base/'results/summary.json').read_text())
    assert len(data)==len({v['key'] for v in data})==3118
    assert Counter(v['outcome'] for v in data)=={'successful':724,'suboptimal':106,'failure':2288}
    ix={v['key']:v for v in data}
    result={}
    for k in data[0]:
        if k in {'task','policy','outcome','key'}:continue
        assert all(math.isfinite(v[k]) and 0<=v[k]<=1 for v in data)
        val=result[k]=compute(data,k)
        for key,key2 in [('eligible_rows','n'),('eligible_cells','eligible'),('matched','matched'),('within_pairs','pairs'),('all_pool','pooled'),('weighted','pairWeighted')]:
            assert abs(val[key]-ref[k][key2])<1e-12,(k,key)
    assert ref['family']['matched']==.5
    return result
if __name__=='__main__':
    result=verify();print('Recomputed',len(result),'analyses')
    for k in ['interleave','primary','both']:print(k,result[k])
    (HOME/'results/diagnostics.json').write_text(json.dumps(result,indent=1,sort_keys=True)+'\n')
