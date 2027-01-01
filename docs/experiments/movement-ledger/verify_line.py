"""Replay every match with a comparison flag, preserving the original detector."""
import csv,sys
import numpy as np
from practice import lab,real

def examine(seed,expected):
    club=lab.side(level=75,formation='4-3-3')
    F,_,E,_=lab.play(club,club,120,seed)
    f=np.frombuffer(F,dtype=lab.Frame)[::2]
    P=np.stack([np.stack([f[k][:,:11],f[k][:,11:]],1) for k in 'xy'],-1).astype(np.float32)
    side=f['side'].astype(int)
    B=np.stack([f['bx'],f['by'],f['bz']],-1)
    still=np.linalg.norm(np.diff(B[:,:2],axis=0,append=np.nan),axis=-1)*5<.05
    live=(side>=0)&~still&(f['t']>15)
    rows=[]
    for team in (0,1):
        Q,b=real.mine(P,B,1-team)
        c=real.carrier(P,B,side,team)
        last=np.nanmin(Q[:,0,1:,0],1)
        at=np.where((c[1:]>0)&(c[1:]!=c[:-1])&live[1:]&(b[1:,0]<60))[0]+1
        for i in at:
            if i<=5 or (c[i-5:i]==c[i]).any() or b[i,0]>=last[i]:continue
            now=f['t'][i]
            who=11*team+c[i]
            later=[e for e in E if now<=e.t<=now+4 and e.what!=13]
            own=who==f['holder'][i]
            ahead=last[i]-Q[i,1,c[i],0]
            shot=goal=touch=False
            for e in later:
                if e.what==8:
                    goal=e.to==team
                    break
                if e.what in (9,10,11) or (e.what in (2,7) and e.who//11!=team):break
                if e.who==who and e.what in (1,2):touch=True
                if e.what==1 and e.who//11==team and e.kind==5:shot=True
            near=np.linalg.norm(Q[i,0,1:]-Q[i,1,c[i]],axis=1).min()
            rows.append([seed,team,now,who,round(float(ahead),4),round(float(near),4),int(own),int(touch),int(shot),int(goal)])
    assert len(rows)==expected,(seed,expected,len(rows))
    return rows
if __name__=='__main__':
    with open(sys.argv[1]) as f: data=list(csv.DictReader(f))
    lab.lib()
    jobs=[(examine,int(q['seed']),int(q['behind'])) for q in data if int(q['behind'])]
    groups=lab.many(jobs)
    with open(sys.argv[2],'w') as file:
        writer=csv.writer(file,lineterminator='\n')
        writer.writerow('seed team t player ahead_m nearest_m holder next_touch shot goal'.split())
        for rows in groups:writer.writerows(rows)
