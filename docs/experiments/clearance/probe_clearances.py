from practice import lab
from practice.movement_replay import TEAM
for seed,who,t in [(230016,11,40.108333587646484),(230042,13,18.59166717529297),(230048,16,54.36666488647461)]:
 team=lab.side(**TEAM);r=lab.Run(team,team,seed,keeps=True).go(t+.25)
 print('CASE',seed,who,t,flush=True)
 v=r.inside(who,t-1e-5);assert v
 q=v.notes.options[v.notes.chosen]; print('actual selected',q.kind,q.who,q.x,q.y,q.pace,q.worth,flush=True)
