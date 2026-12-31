import sys, json, itertools
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from probe import live,tracked
rows=[live('A',g,v,m,s) for g,v,m,s in itertools.product(range(3),range(2),(False,True),range(88001,88005))]
revision=[tracked(g,v,m,s) for g,v,m,s in itertools.product(range(2),range(2),(False,True),range(88001,88003))]
print(json.dumps(dict(starts=rows,revision=revision),separators=(',',':')))
