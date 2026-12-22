from variants import *
from multiprocessing import Pool
import itertools
from movement import PhysicalPlayer
def curve_rows(radius=12.,top=6.,turn=1,secs=6.):
    cx,cy=50.,34.+turn*radius; dt=1/240; lim=dict(top=top,accel=4.,brake=5.,turn_rate=None,side_speed=4.,back_speed=5.6)
    p=pc.with_gait('k',PhysicalPlayer.stationary(50/105,0.,34/68,0.,1.8),0.); p=replace(p,gait=replace(p.gait,style=B.STYLE)); rows=[]
    for i in range(round(secs/dt)):
        t=i*dt; (x,y),(vx,vy)=p.position,p.state[2:]; a=math.atan2(y-cy,x-cx)+turn*.6
        tg=(cx+radius*math.cos(a),cy+radius*math.sin(a)) if t>2 else (x+20,y); f=math.atan2(vy,vx) if math.hypot(vx,vy)>.5 else 0.
        p=p.target(tg,f,t).advance(t,t+dt,**lim)
        if t>4: rows.append((t+dt,{'a':p},None))
    return rows
PAIRS=[('left_thigh','right_thigh'),('left_shin','right_shin'),('left_foot','right_foot'),('left_foot','right_shin'),('left_shin','right_foot'),('left_hand','left_thigh'),('right_hand','right_thigh'),('left_hand','torso'),('right_hand','torso'),('left_hand','chest'),('left_hand','right_hand')]
def one(n):
    rows=curve_rows() if n=='curve12m' else cached(n); S=pose_series(n,'a','',1,rows); K=('hip_flex','knee','df','inv','foot_ext','sh_flex','elbow'); top={}
    for k in K:
        q=[]
        for s in('left','right'):
            for a,b in zip(S,S[1:]):
                if 0<b['t']-a['t']<.01 and max(abs(a['ang'][s,'df']),abs(b['ang'][s,'df']))<75: q.append(abs(b['ang'][s,k]-a['ang'][s,k])/(b['t']-a['t']))
        top[k]=(np.percentile(q,99),max(q))
    # slip: contact spheres of a planted boot, while the lowest sphere is the same one
    slip=[]
    for a,b in zip(S,S[1:]):
        for i,s in enumerate(('left','right')):
            if a['down'][i] and b['down'][i] and 0<b['t']-a['t']<.01:
                fa,fb=a['J'][s,'feet'],b['J'][s,'feet']; j=min(range(len(fa)),key=lambda q:fa[q][2]); slip.append(np.hypot(*(fb[j]-fa[j])[:2])/(b['t']-a['t']))
    ov={}
    for i,(t,pl,_) in enumerate(rows):
        if i%6: continue
        by={}; [by.setdefault(z.zone,[]).append(z) for z in pc.body_zones('a',pl['a'],t)]
        for A,C in PAIRS:
            d=max(1000*(x.radius+y.radius-math.dist(x.centre,y.centre)) for x in by[A] for y in by[C]); ov[A,C]=max(ov.get((A,C),0),d)
    r={k:(min(x['ang'][s,k] for x in S for s in('left','right')),max(x['ang'][s,k] for x in S for s in('left','right'))) for k in K}
    return n,top,(np.percentile(slip,95),max(slip)),{k:round(v) for k,v in ov.items() if v>5},r,[sum(p[1]['a'].gait is not None for p in rows)]
if __name__=='__main__':
    with Pool(4) as p:
        for n,top,sl,ov,r,_ in p.imap(one,['curve12m','walk','jog','run5','sprint','side','back','cut45','cut90','cut135','stop','start','kick_run','tackle_shin','hazard_hip','shield_hold']):
            print('%-11s'%n,'deg/s p99(max):',' '.join('%s %.0f(%.0f)'%(k,*v) for k,v in top.items()),'| slip m/s p95 %.3f max %.2f'%sl); print('            overlap mm:',{' '.join(k):v for k,v in ov.items()})
            if n=='curve12m': print('            ranges',{k:tuple(round(x) for x in v) for k,v in r.items()})
