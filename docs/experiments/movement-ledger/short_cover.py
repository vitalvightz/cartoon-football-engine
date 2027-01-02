"""Existing free runner regression geometry in both orientations, common seeds."""
from practice import lab
import math,csv,sys
def run(seed,flip):
    ours=[(5,34),(20,10),(20,26),(20,42),(20,58),(33,14),(33,34),(33,54),(45,14),(45,34),(45,54)]
    theirs=[(100,34),(80,10),(80,26),(80,42),(80,58),(60,10),(58,34),(52,14),(50,60),(50,30),(25,45)]
    def pos(x,y):return x,68-y if flip else y
    start=lab.start([pos(*xy) for xy in ours+theirs],pos(52,15),18)
    f=lab.play(lab.side(level=75),lab.side(level=75),3.1,seed,start)[0][30]
    gaps=sorted(math.hypot(f.x[i]-f.x[21],f.y[i]-f.y[21]) for i in range(1,11))
    return seed,flip,*gaps[:2]
if __name__=='__main__':
    lab.lib()
    rows=lab.many([(run,i,j) for i in range(835001,835501) for j in (0,1)])
    writer=csv.writer(sys.stdout,lineterminator='\n')
    writer.writerow(['seed','mirror','first','second'])
    writer.writerows(rows)
