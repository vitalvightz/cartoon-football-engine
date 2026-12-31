"""Reuse the prior 96 fixed-pair captures, one executable per probe."""
import sys,json,subprocess,concurrent.futures
from pathlib import Path
root=Path(__file__).resolve().parent
exe=Path(sys.argv[1]).resolve();dest=Path(sys.argv[2]).resolve()
files=sorted((root.parent/'median-persistence-audit/panel').glob('*.bin'),key=lambda f:int(f.stem))
def run(f):
 q=subprocess.run([str(exe),str(f)],capture_output=True,text=True,check=True)
 return None if not q.stdout.strip() else {'case':int(f.stem),**json.loads(q.stdout)}
# Sequential by default, necessary for timing. Use workers only for read-only accuracy probes.
workers=int(sys.argv[3]) if len(sys.argv)>3 else 1
with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as e:
 with dest.open('w') as out:
  for r in e.map(run,files):
   if r:print(json.dumps(r),file=out,flush=True)
