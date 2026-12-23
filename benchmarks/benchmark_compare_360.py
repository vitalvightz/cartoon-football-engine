"""Compare bounded physical engine ground passes with committed StatsBomb 360 data.

Usage: python -m benchmarks.benchmark_compare_360 [--attempts 100]
All engine samples are naturally occurring match states; no defender placements are scripted.
"""
import argparse, csv, json, math, random, time
from collections import Counter, defaultdict
from pathlib import Path
import engine

BANDS=((0.,2.,"0-2m"),(2.,4.,"2-4m"),(4.,6.,"4-6m"),(6.,math.inf,"6m+"))
def band(d):
    for lo,hi,name in BANDS:
        if lo <= d < hi: return name
    return "unknown"
def statsbomb(path):
    out=defaultdict(Counter)
    with open(path,newline='',encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            b=band(float(r['nearest_visible_outfield_opponent_m']))
            out[b]['n']+=1; out[b]['completed']+=int(r['completed'])
            out[b]['distance_sum']+=float(r['recorded_length_m'])
    return {b:dict(n=out[b]['n'],completed=out[b]['completed'],completion_pct=round(100*out[b]['completed']/max(1,out[b]['n']),2),mean_pass_distance_m=round(out[b]['distance_sum']/max(1,out[b]['n']),2)) for _,_,b in BANDS}
def fail(e):
    if e['completed']: return 'completed'
    c=e.get('first_contact') or {}
    if not c: return 'no_contact'
    if c.get('player')==e.get('intended_receiver'): return 'intended_receiver_contact_without_control'
    if c.get('player')==e.get('player_id'): return 'passer_recontact'
    if c.get('player','').split('/')[0] != e.get('team'): return 'opponent_contact'
    return 'other_teammate_contact'
def run(attempts):
    rows=[]; match_rows=[]; started=time.perf_counter(); fixture=0; seed=0
    fixtures=engine.fixtures()[0]
    while len(rows)<attempts:
        h,a=fixtures[fixture%len(fixtures)]; sd=seed
        m=engine.match(engine.new(),h,a,random.Random(sd),physical_pass_limit=4)
        for e in m['actions']:
            team=e['team']; sign=1 if team==h else -1
            advance=sign*(e['intended_target'][0]-e['physical_start'][0])
            d=e['passer_nearest_defender']
            row=dict(fixture=fixture%len(fixtures),seed=sd,home=h,away=a,team=team,pressure_band=band(d),nearest_defender_m=round(d,4),completed=bool(e['completed']),pass_distance_m=round(e['intended_distance'],4),direction='forward' if advance>2 else 'backward' if advance < -2 else 'sideways',launch_speed_m_s=round(math.dist((0,0),e['launch_velocity'][:2]),4),first_contact_player=e.get('first_contact',{}).get('player'),first_contact_kind=e.get('first_contact',{}).get('kind'),intended_receiver=e.get('intended_receiver'),actual_holder=e.get('actual_holder'),failure_cause=fail(e),stop_reason=m['stop_reason'])
            if len(rows)<attempts: rows.append(row)
        match_rows.append(dict(fixture=fixture%len(fixtures),seed=sd,home=h,away=a,passes=len(m['actions']),stop_reason=m['stop_reason']))
        fixture+=1; seed+=1
    runtime=time.perf_counter()-started
    return rows,match_rows,runtime

def summarize(rows):
    out={}
    for _,_,b in BANDS:
        a=[r for r in rows if r['pressure_band']==b]
        out[b]=dict(attempts=len(a),share_pct=round(100*len(a)/max(1,len(rows)),2),completed=sum(x['completed'] for x in a),completion_pct=round(100*sum(x['completed'] for x in a)/max(1,len(a)),2),mean_distance_m=round(sum(x['pass_distance_m'] for x in a)/max(1,len(a)),2),mean_launch_speed_m_s=round(sum(x['launch_speed_m_s'] for x in a)/max(1,len(a)),2),directions=dict(Counter(x['direction'] for x in a)),first_contact=dict(Counter(x['first_contact_kind'] or 'none' for x in a)),failure_causes=dict(Counter(x['failure_cause'] for x in a if not x['completed'])),first_contact_outcome=dict(Counter('no_contact' if not x['first_contact_player'] else 'intended_receiver' if x['first_contact_player']==x['intended_receiver'] else 'passer' if x['first_contact_player']==x['team']+'/'+x.get('player','') else 'teammate' if x['first_contact_player'].startswith(x['team']+'/') else 'opponent' for x in a)),successful_reception=sum(x['completed'] for x in a),first_contact_then_success=sum(x['completed'] and x['first_contact_player']==x['intended_receiver'] for x in a))
    return out
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--attempts',type=int,default=100); ap.add_argument('--statsbomb-csv',default='benchmarks/results/STATS_BOMB_360_PASS_BASELINE.csv'); ap.add_argument('--out',default='benchmarks/results/benchmark_compare_360_100.json'); args=ap.parse_args()
    real=statsbomb(args.statsbomb_csv); rows,matches,seconds=run(args.attempts)
    result=dict(definitions=dict(bands='[0,2), [2,4), [4,6), [6,infinity) metres from passer at pass start',engine='bounded physical_pass_limit=4; nearest eligible outfield defender from engine state at release; completed means intended teammate retained control',statsbomb='committed filtered StatsBomb 360 ground-pass CSV; nearest visible non-keeper opponent from freeze frame at event location; completed means no recorded pass outcome',pressure='natural gameplay only; no deliberately constructed pressure scenarios',limitations='Engine has full simulated defender positions; StatsBomb uses visible freeze-frame defenders only. Engine is bounded short ground passes, StatsBomb has dataset-filtered ground passes. Distance is nearest opponent to passer, not distance to pass lane.'),statsbomb=real,engine=summarize(rows),engine_attempts=len(rows),engine_runtime_seconds=round(seconds,3),engine_attempts_per_second=round(len(rows)/max(seconds,1e-9),3),engine_matches=matches,engine_rows=rows)
    Path(args.out).write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in ('engine_rows','engine_matches')},indent=2))
