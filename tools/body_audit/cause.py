from variants import *
from multiprocessing import Pool
N=['walk','jog','run5','sprint','side','back','cut45','cut90','cut135','turn90','stop','start','kick_run','tackle_shin','shield_rear','shield_hold','hazard_hip']
def one(a):
    n,w=a; S=pose_series(n,'b' if n in('shield_rear','shield_hold') and 0 else 'a',w); r=[]
    for st in(True,False):
        for k,lo,hi in(('df',-51,36 if st else 21),('foot_ext',-20,30),('inv',-13,24)):
            v=[x['ang'][s,k] for x in S for i,s in enumerate(('left','right')) if x['down'][i]==st and abs(x['ang'][s,'df'])<75]
            r.append((100*sum(y<lo or y>hi for y in v)/max(1,len(v)),max(v,default=0,key=abs)))
    return n,w,r,min(x['low'] for x in S)*1000
if __name__=='__main__':
    W=['','A','B','AB','C','ABC']; out={}
    with Pool(4) as p:
        for n,w,r,l in p.imap_unordered(one,[(n,w) for n in N for w in W]): out[n,w]=r,l
    for j,t in enumerate(('STANCE dorsiflexion >35','STANCE foot twist on shin','STANCE in/eversion','SWING dorsiflexion >20','SWING foot twist','SWING in/eversion')):
        print(t,'% of frames out (worst angle)'); print(' '*12,*['%12s'%(w or 'now') for w in W])
        for n in N: print('%-12s'%n,*['%4.0f%% (%4.0f)'%out[n,w][0][j] for w in W])
    print('lowest sole point mm:',{w or 'now':round(min(out[n,w][1] for n in N),1) for w in W})
