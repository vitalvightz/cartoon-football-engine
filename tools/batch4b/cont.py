import sys, json, time, os
sys.path.insert(0, os.getcwd())
import benchmarks.benchmark_batch4b_touch as t
from concurrent.futures import ProcessPoolExecutor
import benchmarks.benchmark_batch4b_validation as v
CAP=int(os.environ.get('CAP','12'))

CASES=[(kind,name,speed,angle,route,skill) for skill in (55,90) for kind,name,speed,angle,route in (
 ('gate','carry_4m',0.,0.,4.),('gate','carry_4m',2.,0.,4.),('gate','carry_4m',3.,0.,4.),
 ('gate','carry_8m',0.,0.,8.),('gate','carry_8m',3.,0.,8.),
 ('gate','turn_90',0.,90.,4.),('gate','turn_90',1.,90.,4.),('gate','turn_90',2.,90.,4.),
 ('gate','turn_180',0.,180.,4.),('gate','turn_180',1.,180.,4.),
 ('stop','stop_2.5m',2.,0.,2.5),('stop','stop_3m',3.,0.,3.),('stop','stop_4m',4.,0.,4.))]
def one(c):
    import signal
    def boom(*a): raise TimeoutError
    signal.signal(signal.SIGALRM,boom); signal.alarm(CAP)
    t0=time.time()
    try:
        return _one(c,t0)
    except TimeoutError:
        return dict(kind=c[0],name=c[1],skill=c[5],speed=c[2],ok=False,final='TIMEOUT',secs=CAP,pen=0,pinch=0)
    finally: signal.alarm(0)
def _one(c,t0):
    kind,name,speed,angle,route,skill=c
    with t.penetration_probe() as probe:
        row=v.run_case('uncontested','carry',speed,angle,(skill,)*5,max_ticks=480 if kind=='gate' else 720,route_m=route,arrive=1. if kind=='gate' else None)
    if kind=='gate': ok=bool(row['reached_target'] and row['kept_control_after_target'])
    else: ok=row['final_control']=='carrier' and row['carrier_target_distance_m']<1.
    return dict(kind=kind,name=name,skill=skill,speed=speed,ok=ok,final=row['final_control'],touches=row['deliberate_dribble_touches'],
        tgt=round(row['carrier_target_distance_m'],2),bc=round(row['ball_carrier_distance_m'],2),prog=round(row['ball_progress_m'],2),
        cspd=round((row['carrier_end_state'][2]**2+row['carrier_end_state'][3]**2)**.5,2),bspd=round((row['ball_end_velocity'][0]**2+row['ball_end_velocity'][1]**2)**.5,2),
        secs=round(time.time()-t0,1),pen=round(1000*probe.max_depth,1),pinch=round(1000*probe.max_pinched_depth,1),loss=row['first_control_loss_s'])
if __name__=='__main__':
    t0=time.time()
    rows=[]
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(one,CASES):
            rows.append(r); print(('OK ' if r['ok'] else '-- ')+' '.join(f'{k}={v}' for k,v in r.items() if k!='ok'),flush=True)
    g=sum(r['ok'] for r in rows if r['kind']=='gate'); s=sum(r['ok'] for r in rows if r['kind']=='stop')
    print(f'GATE {g}/20 STOP {s}/6 lone={max(r["pen"] for r in rows)} pinch={max(r["pinch"] for r in rows)} {time.time()-t0:.0f}s')
    if len(sys.argv)>1: json.dump(rows,open(sys.argv[1],'w'),indent=1)
