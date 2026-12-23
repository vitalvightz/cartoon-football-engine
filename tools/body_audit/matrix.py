from variants import *
from multiprocessing import Pool
def slip(S,q):
    """Velocity over the turf of the boot's own material at its lowest point, planted, m/s (rolling removed)."""
    out=[]
    for a,b in zip(S,S[1:]):
        dt=b['t']-a['t']
        for i,s in enumerate(('left','right')):
            if a['down'][i] and b['down'][i] and 0<dt<.01:
                Ra,ta,Rb,tb=a['J'][s,'R'],a['J'][s,'ankleF'],b['J'][s,'R'],b['J'][s,'ankleF']; rows=[e for e in boot_ends(q,s) if not e[2]]
                c=[Ra@e+ta for e,_,_ in rows]; m=min(range(len(c)),key=lambda j:c[j][2]-rows[j][1]); x=c[m]-V((0,0,rows[m][1])); loc=Ra.T@(x-ta); y=Rb@loc+tb; out.append(np.hypot(*(y-x)[:2])/dt)
    return out
BODIES=[('1.65 m 60 kg',dict(h=1.65,kg=60)),('1.70 m 78 kg',dict(h=1.70,kg=78)),('1.80 m 62 kg',dict(h=1.80,kg=62)),('1.80 m 76 kg',dict()),('1.80 m 95 kg',dict(h=1.80,kg=95)),('1.95 m 78 kg',dict(h=1.95,kg=78)),('2.00 m 100 kg',dict(h=2.0,kg=100)),
 ('weak, poor balance',dict(s=30,b=30)),('strong, balanced',dict(s=95,b=95)),('slow 40/40',dict(pace=40,acc=40,agi=40)),('fast 97/97',dict(pace=97,acc=97,agi=95)),('tired',dict(fit=30,stam=40))]
def cutq(q,v=6.,ang=90):
    p=body(q,30,30,v,0,(60,30),0.); s={}
    def ch(t,p):
        if t>=.5 and 'd' not in s: s['d']=1; h=math.radians(ang); return p.target((p.position[0]+15*math.cos(h),p.position[1]+15*math.sin(h)),h,t,0.)
        return p
    return solo(p,1.6,ch,.4)
def scene(q,n):
    if n=='run5': return run(5.,2.,1.,q)
    if n=='sprint': return solo(body(q,20,34,q['capacity']['top'],0,(95,34),0.),2.,skip=1.)
    if n=='cut90': return cutq(q)
    return SCN['hazard_hip'][3](q,q) if SCN['hazard_hip'][3].__code__.co_argcount else SCN['hazard_hip'][3]()
def one(a):
    (name,kw),n=a; q=ath(**kw); rows=scene(q,n); S=pose_series(n,'a','',1,rows); h=q['height']; f=lambda k,st:[x['ang'][s,k] for x in S for i,s in enumerate(('left','right')) if x['down'][i]==st]
    sl=slip(S,h); v=max(math.hypot(*r[1]['a'].state[2:]) for r in rows)
    Z=pc.body_zones('a',rows[0][1]['a'],rows[0][0]); r={z.zone:z.radius*1000 for z in reversed(Z)}
    return name,n,v,max(f('df',True)),max(f('df',False)),max(abs(y) for y in f('foot_ext',True)),max(f('inv',True)),max(max(f('knee',True)),0),max(f('knee',False)),np.percentile(sl,95),max(sl),r['left_thigh'],r['chest'],max(x['ang']['left','gap'] for x in S)
if __name__=='__main__':
    print(SCN['hazard_hip'][:3])
    J=[(b,n) for n in('run5','sprint','cut90') for b in BODIES]
    with Pool(4) as p:
        last=None
        for r in p.imap(one,J):
            if r[1]!=last: last=r[1]; print('==',last,'| top speed, DF stance max, DF swing max, twist stance max, inversion stance max, knee stance, knee swing, slip p95/max, thigh r, chest r mm, ankle gap mm')
            print('%-20s %.1f | %4.0f %4.0f %4.0f %4.0f %4.0f %4.0f | %.3f/%.2f | %.0f %.0f %.1f'%(r[0],*r[2:]))
        for n in('walk','jog','run5','sprint','cut90','stop','side','back','start'):
            pass
    for n in('walk','jog','run5','sprint','cut45','cut90','stop','start','side','shield_hold','hazard_hip'):
        sl=slip(pose_series(n,'a','',1),1.8); print('slip',n,'p95 %.3f max %.2f km/h'%(3.6*np.percentile(sl,95),3.6*max(sl)))
