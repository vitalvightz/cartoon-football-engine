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

if __name__=='__main__':
    lab.lib()
    jobs=lab.many([(sample,9627101+i,pressure) for i in range(320)])
    with open(sys.argv[1],'w') as f,open(sys.argv[2],'w') as g:
        match=csv.DictWriter(f,fieldnames=jobs[0][0],lineterminator='\n')
        match.writeheader()
        w=csv.writer(g,lineterminator='\n')
        w.writerow('seed third frames ball within3 carrier retained closing advance other_frames other_gap'.split())
        for row,sums in jobs:
            match.writerow(row)
            for j,v in enumerate(sums):w.writerow([row['seed'],j,*v])
