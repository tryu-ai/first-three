"""Optional public overhead camera files for the blind replay only, 2.08 GB."""
from pathlib import Path
import json,hashlib,urllib.request,shutil,concurrent.futures as cf,sys,time,argparse
CAMERAS=json.loads(Path(__file__).with_name('cameras.json').read_text())
def main(root,online):
 root.mkdir(exist_ok=True,parents=True)
 def get(task):
  r=CAMERAS[task]
  dst=root/(task+'.mp4')
  if not dst.exists() and online:
   chunk=dst.with_suffix('.partial')
   for trial in range(3):
    try:
     url='https://huggingface.co/datasets/armnet/'+r['repo']+'/resolve/'+r['rev']+'/'+r['key']
     with urllib.request.urlopen(url,timeout=65) as resp,chunk.open('wb') as f:
      while b:=resp.read(512*1024):
       if f.tell()+len(b)>r['size']:raise ValueError('Check published file size')
       f.write(b)
     if chunk.stat().st_size!=r['size']:raise OSError('incomplete response')
     with chunk.open('rb') as f:
      if hashlib.file_digest(f,'sha256').hexdigest()!=r['sha256']:raise ValueError(task+' digest mismatch')
     chunk.replace(dst);break
    except OSError as ex:
     code=getattr(ex,'code',0)
     print('Unavailable',task,code,flush=True)
     if code in (401,403,404):break
     if trial<2:time.sleep(3*(trial+1))
  if not dst.is_file():return False
  with dst.open('rb') as f:
   if hashlib.file_digest(f,'sha256').hexdigest()!=r['sha256']:raise ValueError(task+' digest mismatch')
  print(task,'verified',dst.stat().st_size,flush=True)
  return True
 with cf.ThreadPoolExecutor(2) as pool:received=list(pool.map(get,CAMERAS))
 if not all(received):raise ValueError('One or more camera files unavailable')
if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('root',type=Path);ap.add_argument('--download',action='store_true')
 args=ap.parse_args();main(args.root,args.download)
