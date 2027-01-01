"""Extract and reconcile signed contributions to each option's position price."""
import csv,sys
from collections import defaultdict
out=csv.writer(sys.stdout,lineterminator='\n')
out.writerow('target_x sample branch time weight px py slot slot_x slot_y nearest charge price'.split())
total=defaultdict(float)
price={}
by=defaultdict(float)
for line in open(sys.argv[1]):
    if not line.startswith('slot,'):continue
    row=line.strip().split(',')[1:]
    x,h,b,t,p,px,py,k,sx,sy,d,v,q=map(float,row)
    total[x]+=v
    price[x]=q
    by[int(b),int(k)]+=v*(1 if x>35 else -1)
    out.writerow(row)
print(total,price,file=sys.stderr)
assert len(total)==2 and all(abs(total[x]-price[x])<1e-6 for x in total)
print(sorted(by.items(),key=lambda pair:-abs(pair[1]))[:10],file=sys.stderr)
