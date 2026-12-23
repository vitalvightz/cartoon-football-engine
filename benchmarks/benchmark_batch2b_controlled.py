"""Controlled Batch 2B diagnostics; monkey-patches telemetry only, never engine rules."""
import argparse, json, math, random, time
from collections import Counter
from pathlib import Path
import engine, passing

def direction(carrier,target,team,home):
    advance=(1 if team==home else -1)*(target[0]-carrier[0])
    return 'forward' if advance>2 else 'backward' if advance < -2 else 'sideways'
def snapshot(players,carrier,defenders):
    cp=players[carrier]; rows=[]
    for k in defenders:
        p=players[k]; dx=cp.position[0]-p.position[0]; dy=cp.position[1]-p.position[1]; d=math.hypot(dx,dy)
        rel=((cp.state[2]-p.state[2])*dx+(cp.state[3]-p.state[3])*dy)/d if d else 0.
        active=p.active.target if p.active else None; pending=p.pending.target if p.pending else None
        rows.append(dict(defender=k,position=list(p.position),velocity=list(p.state[2:]),distance_to_carrier_m=round(d,4),closing_speed_m_s=round(rel,4),active_target=list(active) if active else None,pending_target=list(pending) if pending else None,target_distance_m=round(math.dist(p.position,active),4) if active else None))
    return rows
def run_case(fixture,seed,limit):
    home,away=engine.fixtures()[0][fixture]; events=[]; saved=passing.physical_pass_options
    def traced(origin,players,carrier,options,defenders,kicker_target,clock,limits,cue,surface):
        targets,clear,margins=saved(origin,players,carrier,options,defenders,kicker_target,clock,limits,cue,surface)
        viable=clear or options
        safe=[k for k in viable if margins.get(k,-math.inf)>0]
        fallback=not safe
        if fallback:
            best=max((margins.get(k,-math.inf) for k in viable),default=-math.inf)
            safe=[k for k in viable if margins.get(k,-math.inf)>=best-1.]
        team=0 if carrier.startswith(home+'/') else 1
        pre=Counter(direction(players[carrier].position,t,home if team==0 else away,home) for t in targets.values())
        post_clear=Counter(direction(players[carrier].position,targets[k],home if team==0 else away,home) for k in clear)
        post_lane=Counter(direction(players[carrier].position,targets[k],home if team==0 else away,home) for k in safe)
        events.append(dict(carrier=carrier,team=home if team==0 else away,pre_options=list(options),clear_options=list(clear),viable=list(viable),safe=list(safe),fallback=fallback,margins={k:round(v,4) for k,v in margins.items()},targets={k:list(v) for k,v in targets.items()},pre_direction=dict(pre),after_clearance_direction=dict(post_clear),after_lane_direction=dict(post_lane),defenders=snapshot(players,carrier,defenders)))
        return targets,clear,margins
    passing.physical_pass_options=traced
    start=time.perf_counter()
    try: result=engine.match(engine.new(),home,away,random.Random(seed),physical_pass_limit=limit)
    finally: passing.physical_pass_options=saved
    seconds=time.perf_counter()-start
    for i,e in enumerate(result['actions']):
        if i<len(events): events[i]['selected']=e['intended_receiver']; events[i]['selected_direction']=direction(e['physical_start'][:2],e['intended_target'],e['team'],home)
    return dict(fixture=fixture,seed=seed,limit=limit,runtime_seconds=round(seconds,4),attempts=len(result['actions']),stop_reason=result['stop_reason'],events=events,actions=[dict(completed=e['completed'],direction=e['direction'],intended_distance=e['intended_distance'],nearest_defender_m=e['passer_nearest_defender']) for e in result['actions']])
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--out',default='benchmarks/results/benchmark_batch2b_controlled.json'); args=ap.parse_args()
    pairs=[(0,0),(1,1),(2,2)]
    runs=[run_case(f,s,n) for f,s in pairs for n in (4,12,24)]
    summary={}
    for n in (4,12,24):
        group=[r for r in runs if r['limit']==n]; acts=[a for r in group for a in r['actions']]
        summary[str(n)]=dict(matches=len(group),attempts=len(acts),completed=sum(a['completed'] for a in acts),completion_pct=round(100*sum(a['completed'] for a in acts)/max(1,len(acts)),2),direction=dict(Counter(a['direction'] for a in acts)),stops=dict(Counter(r['stop_reason'] for r in group)),runtime_seconds=round(sum(r['runtime_seconds'] for r in group),3),ordinals={str(i):dict(attempts=sum(len(r['actions'])>=i for r in group),close_under_4m=sum(r['actions'][i-1]['nearest_defender_m']<4 for r in group if len(r['actions'])>=i),backward=sum(r['actions'][i-1]['direction']=='backward' for r in group if len(r['actions'])>=i)) for i in range(1,n+1)})
    data=dict(source_commit='aaa6c3d0b8d3c3f00ac1fdd2abf54e1a6202a6ac',pairs=[dict(fixture=f,seed=s) for f,s in pairs],summary=summary,runs=runs,definitions=dict(pressure='nearest outfield defender distance to carrier at pass release; under 4m marked close',closing_speed='positive means defender closing on carrier along line of centres',pass_direction='attack-relative target x displacement: >2m forward, <-2m backward, otherwise sideways',natural_pressure='only engine-generated kickoff possessions; no defenders placed or moved by benchmark',limitations='pass caps are per kickoff-started match; three fixture/seed pairs only; established open play is not sampled; at most 24 actions per pair; diagnostics capture decision-time states, not continuous trajectories between decisions'))
    Path(args.out).write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8'); print(json.dumps(summary,indent=2))
if __name__=='__main__': main()

