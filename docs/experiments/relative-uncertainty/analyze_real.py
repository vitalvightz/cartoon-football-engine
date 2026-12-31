from pathlib import Path
import ast,collections,json,math
import numpy as np
from scipy.stats import rankdata,norm,spearmanr
p=Path(__file__).resolve().parent
m=ast.parse((p/'analyze.py').read_text());funcs=[n for n in m.body if isinstance(n,ast.FunctionDef)]
exec(compile(ast.Module(body=funcs,type_ignores=[]),'<existing analysis functions>','exec'))
caps=list(map(json.loads,(p/'real-results.jsonl').open()))
rows=[{**r,'case':c['case'],'meta':c['meta']} for c in caps for r in c['rows']]
print('captured starts',len(caps),'with receiving pairs',sum(bool(c['rows']) for c in caps),'pairs',len(rows))
for group,z in [('all real learning',rows),('earlier five learning matches',[r for r in rows if r['meta']['game']<5]),('last two learning matches',[r for r in rows if r['meta']['game']>=5])]:
 if z:
  summarize(z,False,group);summarize(z,True,group)
