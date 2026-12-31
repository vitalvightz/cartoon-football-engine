from pathlib import Path
import json,subprocess,concurrent.futures
p=Path(__file__).resolve().parent
data=p.parent/'median-persistence-audit'
jobs=[]
for f in sorted((data/'panel').glob('*.bin'),key=lambda f:int(f.stem)):
 case=json.loads(f.with_suffix('.json').read_text())['case'];jobs.append(('panel',f,case,[]))
for f in sorted((data/'pressure').glob('*.bin')):
 group=f.stem.rsplit('-',1)[0];incoming=group.startswith('incoming')
 jobs.append(('control',f,group,['2','5'] if incoming else ['1','4']))
def run(job):
 group,path,meta,args=job
 r=subprocess.run([str(p/'eval/shared'),str(path),*args],capture_output=True,text=True,check=True)
 return dict(group=group,case=path.stem,meta=meta,rows=[json.loads(l) for l in r.stdout.splitlines()])
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as e:
 with (p/'shared-results.jsonl').open('w') as out:
  for r in e.map(run,jobs):
   print(json.dumps(r),file=out,flush=True)
