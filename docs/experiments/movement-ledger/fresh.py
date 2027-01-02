"""Independent paired games with conditional pressure measures on the same simulation."""
import csv,sys
import numpy as np
from matches import lab,real,sample

def pressure(P,B,side,live):
    sums=np.zeros((3,9))
    for t in (0,1):
        q,b=real.mine(P,B,t)
        c=real.carrier(P,B,side,1-t)
        controlled=live&(c>0)
        person=q[np.arange(len(c)),1,c]
        def gap(x):
            return np.linalg.norm(q[:,0,1:]-x[:,None,:2],axis=-1).min(axis=1)
        ball,man=gap(b),gap(person)
        stays=real.steady(controlled,5)
        for j in range(1,6):stays&=c==np.roll(c,-j)
        for j in range(3):
            rest=live&(side!=t)&~controlled&(np.clip(b[:,0]//35,0,2)==j)
            mask=controlled&(np.clip(b[:,0]//35,0,2)==j)
            a=np.flatnonzero(mask&stays)
            sums[j]+=[mask.sum(),ball[mask].sum(),(man[mask]<=3).sum(),man[mask].sum(),len(a),
                      (man[a]-man[a+5]).sum(),(person[a,0]-person[a+5,0]).sum(),rest.sum(),ball[rest].sum()]
    return sums

def cover_observations(P,B,side,live):
    from reception import receipts
    return pressure(P,B,side,live),receipts(P,B,side,live)

if __name__=='__main__':
    lab.lib()
    first,count=(9734101,105) if '--cover' in sys.argv else (9627101,320)
    observe=cover_observations if count==105 else pressure
    jobs=lab.many([(sample,first+i,observe) for i in range(count)])
    if count==105:
        with open(sys.argv[1].replace('cover-','receipts-'),'x') as h:
            out=csv.writer(h,lineterminator='\n')
            out.writerow('seed defending frame receiver retained first last early touch same toward x'.split())
            for row,(_,entries) in jobs:
                for r in entries:out.writerow([row['seed'],*r])
        jobs=[(row,p) for row,(p,_) in jobs]
    with open(sys.argv[1],'w') as f,open(sys.argv[2],'w') as g:
        match=csv.DictWriter(f,fieldnames=jobs[0][0],lineterminator='\n')
        match.writeheader()
        w=csv.writer(g,lineterminator='\n')
        w.writerow('seed third frames ball within3 carrier retained closing advance other_frames other_gap'.split())
        for row,sums in jobs:
            match.writerow(row)
            for j,v in enumerate(sums):w.writerow([row['seed'],j,*v])
