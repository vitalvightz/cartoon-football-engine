"""Paired Batch 4B continuity comparison across checkouts of this repository.

    python -m benchmarks.benchmark_batch4b_compare_versions <checkout_dir> <out.json>

Runs the same 36 uncontested carry/turn starts (speed 0/3/6 m/s, route angle
0/90/180 deg, skill 55/90, 4 m and 8 m routes) against that checkout's own
physics and records only quantities every version can report: endpoint
control, controlled fraction, deliberate touches, ball and carrier progress
along the route, ball-carrier distance, and the deepest overlap between the
ball and a single player's limb (overlap involving two players at once is
excluded and is a different, documented defect). Used for baseline d738ce5 vs
042ab14 vs later commits.
"""
import sys, json, math, statistics as st
sys.path[:0] = [sys.argv[1], sys.argv[1] + '/benchmarks']    # older checkouts keep the scripts at the top
try: import physics as pc
except ImportError: import physics_clock as pc    # its name in older checkouts
import ball
from tests.swap import swap
import benchmark_batch4b_validation as v
origin=(50.,34.)
def probe_run(action,speed,angle,skill):
    worst=[0.]; orig=pc.advance_tick
    def adv(b,players,**kw):
        out=orig(b,players,**kw); end,upd=out[0],out[1]
        at=kw.get('time_origin',0.)+end.elapsed
        deepest={}
        for k,p in upd.items():
            for z in pc.body_zones(k,p,at):
                d=z.radius+ball.BALL_RADIUS-math.dist(end.position,z.centre)
                if d>deepest.get(k,0.): deepest[k]=d
        touching=[d for d in deepest.values() if d>0]
        if len(touching)==1: worst[0]=max(worst[0],touching[0])
        return out
    with swap(pc,advance_tick=adv): r=v.run_case('uncontested',action,speed,angle,(skill,)*5)
    return r,worst[0]
rows=[]
for action,route in (('carry',4.),('dribble',8.)):
  for speed in (0.,3.,6.):
    for angle in (0.,90.,180.):
      for skill in (55,90):
        r,pen=probe_run(action,speed,angle,skill)
        a=math.radians(angle); d=(math.cos(a),math.sin(a))
        tgt=(origin[0]+route*d[0],origin[1]+route*d[1])
        be=r['ball_end_position'][:2]; ce=r['carrier_end_state'][:2]
        proj=lambda p:(p[0]-origin[0])*d[0]+(p[1]-origin[1])*d[1]
        rows.append(dict(route=route,speed=speed,angle=angle,skill=skill,final=r['final_control'],
            controlled_fraction=r['controlled_seconds']/max(r['stop_time_s'],1e-9),touches=r['deliberate_dribble_touches'],
            ball_progress=proj(be),carrier_progress=proj(ce),ball_carrier=math.dist(be,ce),
            tgt_dist=math.dist(ce,tgt),max_sep=r['max_carrier_ball_separation_m'],penetration_mm=1000*pen,
            arrived=bool(math.dist(ce,tgt)<1. and r['final_control']=='carrier')))
def agg(sel):
    g=[r for r in rows if sel(r)]
    return dict(n=len(g),final_carrier=sum(r['final']=='carrier' for r in g),arrived_with_ball=sum(r['arrived'] for r in g),
        median_ball_progress=round(st.median(r['ball_progress'] for r in g),2),mean_controlled=round(st.mean(r['controlled_fraction'] for r in g),3),
        mean_touches=round(st.mean(r['touches'] for r in g),2),median_max_sep=round(st.median(r['max_sep'] for r in g),2),
        worst_penetration_mm=round(max(r['penetration_mm'] for r in g),1))
out=dict(all=agg(lambda r:True),straight=agg(lambda r:r['angle']==0),turn_90=agg(lambda r:r['angle']==90),turn_180=agg(lambda r:r['angle']==180),
         standing=agg(lambda r:r['speed']==0),moving=agg(lambda r:r['speed']>0),rows=rows)
json.dump(out,open(sys.argv[2],'w'),indent=1)
print(sys.argv[1].split('/')[-1],{k:v for k,v in out.items() if k!='rows'})
