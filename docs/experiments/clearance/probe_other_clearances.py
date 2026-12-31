import json,math
from practice import lab
from practice.movement_replay import TEAM
rows=json.load(open('../clearance-refresh-results/candidate-shot-trace.json'))
wanted={(230005,3),(230006,8),(230008,21),(230026,16),(230005,12),(230013,3)}
for row in rows:
 for q in row['clearances']:
  e=q['release'];seed=row['seed'];who=e[2]
  if (seed,who) not in wanted:continue
  team=lab.side(**TEAM);r=lab.Run(team,team,seed,keeps=True).go(e[0]+.01)
  F,T,E,C=r.told();th=next((q for q in reversed(T) if q.who==who and q.t<=e[0] and q.holder==who%11),None)
  if th is None:print('NO HELD THOUGHT',seed,who,flush=True);continue
  print('CASE',seed,who,e[0],th.t,flush=True)
  v=r.inside(who,max(0.,th.t-1e-5));assert v
  o=v.notes.options[v.notes.chosen];mapped=e[7:9] if who<11 else [105-e[7],68-e[8]]
  print('MATCH',o.kind==e[4] and o.who==-1 and math.dist([o.x,o.y],mapped)<.05,'selected',o.kind,o.who,o.x,o.y,o.pace,o.worth,flush=True)
