import json,subprocess,concurrent.futures
from pathlib import Path
p=Path(__file__).resolve().parent
def run(f):
 m=json.loads(f.with_suffix('.json').read_text())
 q=subprocess.run([str(p/'eval/shared'),str(f),str(m['observer']),'5'],capture_output=True,text=True,check=True)
 return dict(group='real',case=f.stem,meta=m,rows=[json.loads(l) for l in q.stdout.splitlines()])
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as e:
 with (p/'real-results.jsonl').open('w') as out:
  for r in e.map(run,sorted((p/'real-incoming').glob('*.bin'),key=lambda f:int(f.stem))):print(json.dumps(r),file=out,flush=True)
