from clean import run
from practice import lab
import sys,json
case=sys.argv[1];k=int(sys.argv[2]);full=bool(int(sys.argv[3]));lab.lib()
r=run(case,k,.5,full,'ordinary')
print(json.dumps(r,separators=(',',':')))
