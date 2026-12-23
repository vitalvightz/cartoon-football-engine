import sys, os, math
sys.path.insert(0, os.getcwd())
import physics as pc, benchmarks.benchmark_batch4b_validation as v
from tests.swap import swap
speed=float(sys.argv[1]); angle=float(sys.argv[2]); route=float(sys.argv[3]); skill=int(sys.argv[4]); ticks=int(sys.argv[5]) if len(sys.argv)>5 else 720
orig=pc.advance_tick
log=[]
def adv(state,players,**kw):
    end,up,ev=orig(state,players,**kw)
    c=up['carrier']; ctl=c.control
    for e in ev:
        if e['kind']=='player_contact' and e['player']=='carrier':
            log.append(f"  CONTACT t={end.elapsed:.3f} zone={e['zone']} action={e.get('action')} ballv_in={tuple(round(x,2) for x in state.velocity)}")
    if end.ticks%12==0 and end.tick_fraction==1:
        log.append(f"t={end.elapsed:.3f} c=({c.position[0]:.2f},{c.position[1]:.2f}) cv=({c.state[2]:.2f},{c.state[3]:.2f}) face={math.degrees(c.facing):.0f} ball=({end.position[0]:.2f},{end.position[1]:.2f}) bv=({end.velocity[0]:.2f},{end.velocity[1]:.2f}) d={math.dist(c.position,end.position[:2]):.2f} ctl={ctl.action if ctl else None} tgt={c.active.target if c.active else None}")
    return end,up,ev
with swap(pc,advance_tick=adv): row=v.run_case('uncontested','carry',speed,angle,(skill,)*5,max_ticks=ticks,route_m=route,arrive=None if len(sys.argv)>6 else 1.)
print('\n'.join(log))
print({k:row[k] for k in ('final_control','possession_changes','carrier_target_distance_m','kept_control_after_target','reached_target')})
