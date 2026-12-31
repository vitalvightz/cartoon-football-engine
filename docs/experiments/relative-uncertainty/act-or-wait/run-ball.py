from pathlib import Path
import json,subprocess,concurrent.futures
p=Path(__file__).resolve().parent
jobs=[(group,f) for group in ('panel','pressure') for f in sorted((p.parent/'median-persistence-audit'/group).glob('*.bin'))]
def job(j):
 group,f=j
 q=subprocess.run([str(p/'eval/ball'),str(f)],capture_output=True,text=True,check=True)
 return {'group':group,'case':f.stem,'rows':[json.loads(l) for l in q.stdout.splitlines()]}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as e,(p/'ball.jsonl').open('w') as out:
 for x in e.map(job,jobs):print(json.dumps(x),file=out,flush=True)
