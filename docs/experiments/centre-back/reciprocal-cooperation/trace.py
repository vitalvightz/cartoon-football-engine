"""Small live responsibility diagnostics, not a new simulation runner.
Repeatedly inspect the real off-ball thinking entry point with lab.Run.inside.
Run against accepted base and diagnostic-only instrumentation; actual choices
and trajectories must be identical.
"""
import sys,json,gzip
from pathlib import Path
import numpy as np
from practice import lab,replay
from tactics import formation_slots

FAMILIES=('press_cover','exchange','screen','shared_screen','occupied','last_man','stale','back_three','asymmetric','manager_change')
def fixture(family,k,legal_screen=True):
    p=np.array([(4,34),(38,62),(28.2,30.5),(20,40),(39,7),(43,54),(39,34),(43,14),(60,54),(58,34),(60,14),
       (100,34),(83,55),(83,42),(83,25),(83,10),(62,54),(62,32),(62,17),(49,53),(31,30),(22,43)],float)
    v=np.zeros((22,2));v[2]=(1.2,-.2);v[3]=(-.8,1.1);v[20]=(-.8,0);v[21]=(-1.1,.5)
    if family=='exchange':p[[2,3]]=p[[3,2]];v[[2,3]]=v[[3,2]]
    if family in ('screen','shared_screen','screen_away','screen_broken','screen_exchange'):
        p[3]=(27.4,35.2);v[3]=0;v[21]=0
        if legal_screen:p[1]=(17,62) # distant goal-side defender keeps nominated runner legal; does not screen local lanes
        if family=='shared_screen':p[19]=(22.8,41.6)
        if family=='screen_away':v[3]=(0,3)
        if family=='screen_broken':p[20]=(24.2,30);v[20]=(-3.5,0)
        if family=='screen_exchange':p[[2,3]]=p[[3,2]];v[[2,3]]=v[[3,2]]
    if family=='occupied':
        p[19]=(22,18);v[19]=(-1.1,-.5)
        p[3]=(20,41);v[3]=(-.8,1.1)
    if family=='last_man':
        p[0]=(12,50);p[2]=(7,34);p[3]=(23,42);p[20]=(14,34);p[21]=(16,46)
        v[2]=(-1.5,0);v[3]=(1.5,0);v[20]=(-3,0)
    if family=='stale':
        p[3]=(17,46);v[3]=(-1.5,.8)
        p[1]=(20,44);v[1]=0 # visible obstruction near the partner
    if k%2:p[:,1]=68-p[:,1];v[:,1]*=-1
    form='3-5-2' if family=='back_three' else '4-3-3'
    h=lab.side(level=75,formation=form,keeping=75,**({'vision':30,'knows':.6} if family=='stale' else {}))
    a=lab.side(level=75,formation='4-3-3',keeping=75)
    if family=='asymmetric':
        h.plan.without.dx[2]-=4;h.plan.without.dx[3]+=3
    change=()
    if family=='manager_change':
        changed=lab.side(level=75,formation='3-5-2',keeping=75)
        change=(lab.change(1.5,'sides',sides=(changed,a)),)
    return p,v,h,a,form,change

def option(o):return [int(o.kind),int(o.who),float(o.x),float(o.y),float(o.pace),float(o.worth),float(o.gain),float(o.price),float(o.effort)]
def run(family,k,prior=None,legal_screen=True):
    if prior is None:
        p,v,h,a,form,change=fixture(family,k,legal_screen); ball=p[20]; holder=20; seed=9370100+k; players=[2,3]
    else:
        p=np.asarray(prior['p']);v=np.asarray(prior['v']);form=prior['formation'];change=()
        h=lab.side(level=prior['level'],formation=form,height=prior['height'],keeping=75);a=lab.side(level=prior['level'],formation='4-3-3',keeping=75)
        ball=prior['ball'];holder=prior['holder'];seed=prior['seed']
        players=sorted(set([prior['player'],*(i+1 for i,s in enumerate(formation_slots(form)) if s[0]=='CB')]))
    r=lab.Run(h,a,seed,lab.start(p.tolist(),tuple(ball),holder),changes=change,keeps=True,sees_all=False)
    r._lib();v=np.ascontiguousarray(v,dtype=np.float64);replay.lib().pitch_moving(r.w,v.ctypes.data);r.go(6)
    F,T,E,_=r.told()
    frames=[[float(f.t),list(f.x),list(f.y),float(f.bx),float(f.by),int(f.holder)] for f in F]
    thoughts=[[float(t.t),int(t.who),int(t.holder),option(t.chose)] for t in T]
    events=[[float(e.t),int(e.what),int(e.who),int(e.to),int(e.kind),float(e.x),float(e.y),float(e.tx),float(e.ty)] for e in E]
    notes=[]
    for me in players:
        for at in [0,3.98]:
            x=r.inside(me,at)
            if x is None:continue
            n=x.notes;d=dict(me=me,t=float(x.t),holder=int(n.holder),ball=[n.ball_x,n.ball_y],x=list(n.x),y=list(n.y),age=list(n.age),sight=list(n.sight),unsure=list(n.unsure),where=list(n.next_x),where_y=list(n.next_y),risk=list(n.risk),future=[n.future_holder,n.future_weight],options=[option(o) for o in n.options[:n.n]],choice=int(n.chosen),felt=list(n.felt[:n.n]),doubt=n.doubt,sure=n.sure,kept=bool(n.kept))
            if hasattr(n,'partner'):d['partner']=[n.partner,n.partner_way,n.partner_options,n.partner_screens,n.partner_evidence,n.partner_response,n.partner_x,n.partner_y]
            if getattr(n,'responsibilities',False):
                for field in ('known_vx','known_vy','role_x','role_y','base_pressure','base_hold','base_arrival','forecast_pressure','forecast_hold','slot_peer','runner_peer','runner_gap','runner_doubt','slot_gap','legal','target_x','target_y','target_time','route_chance','body_screen','possible_stop','arrival','forecast_stop','after_hold'):
                    d[field]=list(getattr(n,field))
            notes.append(d)
    return dict(family=family,k=k,form=form,roles=['GK',*(p[0] for p in formation_slots(form))],manager_dx=list(h.plan.without.dx),manager_dy=list(h.plan.without.dy),start=p.tolist(),frames=frames,thoughts=thoughts,events=events,notes=notes)

if __name__=='__main__':
    lab.lib()
    if len(sys.argv)>3 and sys.argv[2]=='unit':
        prior=json.load(gzip.open(sys.argv[3],'rt'))
        # Existing original and adverse captures, both mirrored starts, no
        # selection on candidate outcome. Full-unit CB observers only.
        cases=[q for q in prior if ':' in q['family'] and q['k']<2]
        rows=lab.many([(run,q['family'],q['k'],q) for q in cases])
    else:
        initial=len(sys.argv)>2 and sys.argv[2]=='initial'
        families=FAMILIES if len(sys.argv)==2 or initial else tuple(sys.argv[2:]);rows=lab.many([(run,f,k,None,not initial) for f in families for k in range(2)])
    Path(sys.argv[1]).write_text(json.dumps(rows,separators=(',',':')))
    print(len(rows),'six-second live runs (CB observers, five inspection times)',flush=True)
