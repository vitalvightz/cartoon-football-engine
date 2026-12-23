"""Replay Batch 3A failures and matched expanded seed/holdout diagnostics."""
import json, math, random, time
from pathlib import Path
from collections import Counter
import engine, passing

SOURCE = json.loads(Path('benchmarks/results/benchmark_batch3a_possession.json').read_text(encoding='utf-8'))
FAILURES = [(r['scenario'], r['seed'], i) for r in SOURCE['runs'] if r['phase']
            for i, a in enumerate(r['actions']) if not a['completed']]

def fixture_for(scenario): return 0 if scenario == 'high_press' else 1

def run(scenario, seed, phase, limit=4, override=None):
    home, away = engine.fixtures()[0][fixture_for(scenario)]
    option_rows=[]; choice_index=-1; override_result=None
    old_options=passing.physical_pass_options; old_choices=random.Random.choices
    def traced(*args, **kwargs):
        nonlocal choice_index
        result=old_options(*args, **kwargs)
        origin, players, carrier, options, defenders = args[:5]
        targets, clear, margins = result
        viable=clear or options
        safe=[k for k in viable if margins.get(k, -math.inf)>0]
        if not safe:
            best=max(margins.get(k,-math.inf) for k in viable)
            safe=[k for k in viable if margins.get(k,-math.inf)>=best-1.]
        choice_index+=1
        option_rows.append(dict(index=choice_index, carrier=carrier, origin=list(origin),
            options=list(options), clear=list(clear), safe=list(safe),
            targets={k:list(v) for k,v in targets.items()},
            margins={k:round(v,6) for k,v in margins.items()},
            players={k:dict(position=list(p.position),state=list(p.state),facing=p.facing,
                active_target=list(p.active.target) if p.active else None,
                pending_target=list(p.pending.target) if p.pending else None)
                for k,p in players.items()}, defenders=list(defenders)))
        return result
    def choices(self, population, weights=None, *, cum_weights=None, k=1):
        nonlocal override_result
        chosen=old_choices(self,population,weights,cum_weights=cum_weights,k=k)
        if override and option_rows and option_rows[-1]['index']==override['index']:
            key=override['receiver']
            if key in population:
                override_result=dict(index=override['index'],receiver=key,draw=chosen[0])
                return [key]
        return chosen
    passing.physical_pass_options=traced; random.Random.choices=choices
    start=time.perf_counter()
    try:
        result=engine.match(engine.new(),home,away,random.Random(seed),
            physical_pass_limit=limit,physical_possession_phase=phase,physical_scenario=scenario)
    finally:
        passing.physical_pass_options=old_options; random.Random.choices=old_choices
    return dict(scenario=scenario,seed=seed,phase=phase,override=override_result,
        runtime_seconds=round(time.perf_counter()-start,4),stop=result['stop_reason'],
        options=option_rows,actions=[dict(completed=e['completed'],direction=e['direction'],intended_receiver=e['intended_receiver'],
            actual_holder=e['actual_holder'],physical_start=e['physical_start'],physical_end=e['physical_end'],
            target=e['intended_target'],distance=e['intended_distance'],launch_velocity=e['launch_velocity'],
            first_contact=e['first_contact'],touches=e['touches'],terminal=e['terminal'],
            restart=e['restart'],start_clock=e['start_clock'],physical_clock=e['physical_clock'])
            for e in result['actions']])

def direction(origin,target,team,home):
    dx=(1 if team==home else -1)*(target[0]-origin[0])
    return 'forward' if dx>2 else 'backward' if dx < -2 else 'sideways'

def main():
    alt_runs=[]
    # Derive one alternate forward candidate from the exact Batch 3A release telemetry.
    for scenario,seed,index in FAILURES:
        source_run=next(r for r in SOURCE['runs'] if r['scenario']==scenario and r['seed']==seed and r['phase'])
        action=source_run['actions'][index]; sample=source_run['telemetry'][index]
        home,_=engine.fixtures()[0][fixture_for(scenario)]
        forward=[k for k in sample['safe'] if k!=action['intended_receiver']
                 and direction(sample['carrier_position'],sample['targets'][k],sample['team'],home)=='forward']
        if not forward: continue
        alt=max(forward,key=lambda k:sample['targets'][k][0] if sample['team']==home else -sample['targets'][k][0])
        replay=run(scenario,seed,True,index+1,dict(index=index,receiver=alt))
        alt_runs.append(dict(scenario=scenario,seed=seed,ordinal=index,
            original_receiver=action['intended_receiver'],alternative=alt,
            original_margin=sample['margins'].get(action['intended_receiver']),
            alternative_margin=sample['margins'].get(alt), replay=replay))

    expanded=[]
    for scenario in ('deep_build_up','midfield_possession','high_press','attacking_third'):
        for seed in (3,4,5,6,7):
            for phase in (False,True): expanded.append(run(scenario,seed,phase))
    summary={}
    for scenario in ('deep_build_up','midfield_possession','high_press','attacking_third'):
        summary[scenario]={}
        for phase in (False,True):
            group=[r for r in expanded if r['scenario']==scenario and r['phase']==phase]
            actions=[a for r in group for a in r['actions']]
            summary[scenario]['phase' if phase else 'baseline']=dict(
                matches=len(group),attempts=len(actions),completed=sum(a['completed'] for a in actions),
                completion_pct=round(100*sum(a['completed'] for a in actions)/max(1,len(actions)),2),
                runtime_seconds=round(sum(r['runtime_seconds'] for r in group),3),
                directions=dict(Counter(a['direction'] for a in actions)) if actions and 'direction' in actions[0] else {},
                stops=dict(Counter(r['stop'] for r in group)))
    data=dict(source_commit='ee015e9e9072f62ade158c380eace4045bf32959',
        expanded_seeds=[3,4,5,6,7],train_seeds=[3,4,5],holdout_seeds=[6,7],
        original_failures=len(FAILURES),alternative_forward_tests=alt_runs,
        expanded_runs=expanded,expanded_summary=summary,
        limitations=['Alternative candidates are tested one at a time at the original failed release decision. Earlier decisions replay from the same seed; the original RNG selection draw is consumed before substitution. The run ends after the candidate pass.',
        'Seeds 6 and 7 are held out from the exploratory seeds 3, 4 and 5. The original Batch 3A seeds 0, 1 and 2 are a separate historical sample.',
        'Diagnostic scenario starts are constructed open-play states, not naturally occurring full-match possessions.'])
    Path('benchmarks/results/benchmark_batch3b_replays.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(alternatives=len(alt_runs),summary=summary),indent=2))
if __name__=='__main__': main()
