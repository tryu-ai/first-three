"""Pick same-task, same-checkpoint contrasts in one public camera container before scoring."""
import argparse,random,json,hashlib
from collections import defaultdict
from pathlib import Path
from episodes import episodes
def choose(rows,seed=20261214):
    pools=defaultdict(list)
    for r in rows:
        if r['outcome']=='suboptimal':continue
        pools[r['task'],r['policy'],r['checkpoint'],r['repo'],r['camera']].append(r)
    pairs=defaultdict(list)
    for k,group in sorted(pools.items()):
        for a in group:
            if a['outcome']!='successful':continue
            for b in group:
                if b['outcome']=='failure':pairs[k[0]].append([a,b])
    rng=random.Random(seed); order=sorted(pairs);rng.shuffle(order)
    result=[]
    for key in order:
        pair=rng.choice(pairs[key]);rng.shuffle(pair)
        result.append(dict(task=key,pairs=len(pairs[key]),examples=pair))
    return result
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('root',type=Path);ap.add_argument('out',type=Path)
    ns=ap.parse_args();rows=episodes(ns.root);chosen=choose(rows)
    for q in chosen:print(q['task'],q['pairs'],q['examples'][0]['policy'],[r['key'] for r in q['examples']])
    print('Available same-container pairs',len(chosen))
    ns.out.write_text(json.dumps(chosen,indent=2,ensure_ascii=False)+'\n')
