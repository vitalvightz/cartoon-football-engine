"""compare.py for folders. versus.py [--all] name=folder ...  Keeps results."""
import sys,json,math,os; sys.path.insert(0,'/home/user/cartoon-football-engine')
from practice import compare as c; import hashlib,pathlib
D='/tmp/claude-0/s/052460852869/scratchpad/'; al='--all' in sys.argv; A=[a.split('=') for a in sys.argv[1:] if '=' in a]; B=c.BATCHES if al else c.BATCHES[:1]; J=[]
def key(f): return hashlib.sha1(b''.join(p.read_bytes() for p in sorted(pathlib.Path(f,'practice').glob('**/*.[ch]pp'))+[pathlib.Path(f,'practice/lab.py')])).hexdigest()[:12]
os.makedirs(D+'scores',exist_ok=True)
for n,f in A:
    js=[]
    for b in B:
        p=f'{D}scores/{key(f)}-{b}.json'
        if not os.path.exists(p): json.dump(c.ask(f,f'score({b})'),open(p,'w'))
        js.append(json.load(open(p)))
    J.append(js)
real={**json.loads((c.ROOT/'practice/real.json').read_text()),**c.REAL}; M=[{k:sum(j[k] for j in js)/len(js) for k in js[0]} for js in J]; keys=[k for k in M[0] if k in real and 'goes on for' not in k]
marks=[k for k in M[0] if k in real and 'goes on for .9' not in k and 'somebody in front within 5 m, km' not in k]; far=lambda m: sum(min(1.5,abs(math.log(max(m[k],.01)/real[k]))) for k in marks)/len(marks)
print(f'{"":60}{"real":>9}'+''.join(f'{n[:10]:>11}' for n,_ in A))
for k in keys: print(f'{k[:59]:60}{real[k]:9.2f}'+''.join(f'{m[k]:11.2f}' for m in M))
print(f'{"distance":69}'+''.join(f'{far(m):11.3f}' for m in M)); print(' | '.join(' '.join(f'{far(j):.3f}' for j in js) for js in J))
