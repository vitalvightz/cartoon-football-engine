import json,subprocess
from pathlib import Path
p=Path(__file__).resolve().parent
rows=[r for r in map(json.loads,(p/'movement.jsonl').open()) if not r['old_switch'] and r.get('next_truth') and r['next_holder']==r['holder'] and r['next_perceived_holder']==r['perceived_holder'] and r['next_perceived_side']==r['perceived_side']]
assert len(rows)==19
with (p/'aligned.jsonl').open('w') as out:
 for r in rows:
  q=subprocess.run([str(p/'aligned/aligned'),str(p.parent/'median-persistence-audit/panel'/f"{r['case']}.bin"),str(r['idx'])],capture_output=True,text=True,check=True)
  print(json.dumps({'case':r['case'],**json.loads(q.stdout)}),file=out)
