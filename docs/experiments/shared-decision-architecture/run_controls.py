import json,sys
from pathlib import Path
from practice import lab
from clean import run
from freeze import run as freeze
jobs=[]
for case in ('runner_moves','support','wide','breakthrough','last_man'):
 for m in range(2):
  jobs.append((run,case,m,.5,False,'ordinary'))
for case in ('runner_moves','support'):
 jobs.append((run,case,0,.5,True,'ordinary'))
lab.lib(); rows=lab.many(jobs)
Path(sys.argv[1]).write_text(json.dumps(rows,separators=(',',':')))
