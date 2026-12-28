import json,glob
o=json.load(open(glob.glob('/tmp/claude-0/s/052460852869/scratchpad/sens-now.json')[0])); K=['passes that come off','passes','shots','goals','tackles won','beaten','nearest defender to the ball, m','wide with the ball','offside','got it behind the defence']
R=json.load(open('/home/user/cartoon-football-engine/practice/real.json'))
import math
def flat(m): d={k:v for k,v in m.items() if not isinstance(v,dict)}; d.update(m['phases']); return d
print(list(o),list(o['now'])[21:],list(o['now']['phases'])[:40])
for n,m in o.items(): f=flat(m); print(f'{n:22}',' '.join(f'{f[k]:7.2f}' for k in K),{k[:28]:round(f[k],2) for k in f if 'goal side, ball' in k})
