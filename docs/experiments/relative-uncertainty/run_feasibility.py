"""Reproduce only the diagnostic pair-cost and sparse-sensitivity checks."""
from pathlib import Path
import json,subprocess,concurrent.futures
p=Path(__file__).resolve().parent
fs=sorted((p.parent/'median-persistence-audit/panel').glob('*.bin'),key=lambda f:int(f.stem))
# No concurrent work during cost timing.
with (p/'cost-pairs.log').open('w') as out:
 for f in fs:
  q=subprocess.run([str(p/'cost-eval/cost'),str(f)],capture_output=True,text=True,check=True)
  print(f.name,q.stdout.strip(),file=out,flush=True)
for exe,dest in [('sensitivity','sensitivity-results.jsonl'),('markers','markers-results.jsonl')]:
 def run(f):
  q=subprocess.run([str(p/'cost-eval'/exe),str(f)],capture_output=True,text=True,check=True)
  return None if not q.stdout.strip() else {'case':int(f.stem),**json.loads(q.stdout)}
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as e:
  with (p/dest).open('w') as out:
   for r in e.map(run,fs):
    if r:print(json.dumps(r),file=out,flush=True)
