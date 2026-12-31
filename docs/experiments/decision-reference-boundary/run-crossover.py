from pathlib import Path
import subprocess,json,concurrent.futures
p=Path(__file__).resolve().parent
files=sorted((p.parent/'median-persistence-audit/panel').glob('*.bin'),key=lambda x:int(x.stem))
def f(path):
 q=subprocess.run([str(p/'eval/crossover'),str(path)],capture_output=True,text=True,check=True)
 return {'case':int(path.stem),'rows':[json.loads(x) for x in q.stdout.splitlines()]}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as e,(p/'crossover.jsonl').open('w') as out:
 for x in e.map(f,files):print(json.dumps(x),file=out,flush=True)
