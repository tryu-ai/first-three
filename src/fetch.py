"""Retrieve checksum-verified numeric tables only from the public Armnet revisions."""
from pathlib import Path
from hashlib import sha256
import concurrent.futures as cf,json,urllib.request,urllib.error,time,argparse,random
MANIFEST=json.loads((Path(__file__).parent/'public.json').read_text())
def checksum(path):
 return sha256(path.read_bytes()).hexdigest()
def fetch(root,online):
 jobs=[(repo,details['rev'],key,val) for repo,details in MANIFEST.items() for key,val in details['files'].items()]
 def go(job):
  repo,rev,key,sig=job
  out=root/repo/key
  if out.is_file():
   if checksum(out)!=sig: raise ValueError('Unexpected file '+key)
   return True
  if not online: return False
  out.parent.mkdir(exist_ok=True,parents=True)
  for attempt in range(4):
   try:
    u='https://huggingface.co/datasets/armnet/'+repo+'/resolve/'+rev+'/'+key
    with urllib.request.urlopen(u,timeout=45) as r:raw=r.read(10_000_000)
    if sha256(raw).hexdigest()!=sig:raise ValueError('Public release hash mismatch')
    with out.open('xb') as f:f.write(raw)
    return True
   except (OSError,urllib.error.URLError) as e:
    code=getattr(e,'code',0)
    if code in (401,403,404):break
    if attempt<3:time.sleep((8 if code==429 else 1.2)*2**attempt+random.random())
  print('Missing',repo,key,flush=True);return False
 with cf.ThreadPoolExecutor(4) as pool:
  ready=0
  for n,ok in enumerate(pool.map(go,jobs),1):
   ready+=ok
   if n%20==0:print('Checked',n,'ready',ready,flush=True)
 if ready!=len(jobs):raise ValueError('Incomplete public release, retry later')
 print('Verified',ready,flush=True)
if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('root',type=Path);ap.add_argument('--download',action='store_true')
 args=ap.parse_args();fetch(args.root,args.download)
