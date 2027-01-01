"""Side-swapped comparisons using the existing #172 diagnostic mixed-brain hook."""
import ctypes as C,csv,sys
from practice import lab
import numpy as np
def mixed(seed,candidate):
    lib=lab.lib()
    lib.pitch_mixed.argtypes=[C.c_uint,C.c_char_p,C.c_char_p]
    lib.pitch_mixed.restype=C.c_bool
    paths=[sys.argv[1].encode(),sys.argv[1].encode()]
    paths[candidate]=sys.argv[2].encode()
    assert lib.pitch_mixed(1<<candidate,*paths)
    side=lab.side(level=75,formation='4-3-3')
    F,_,E,_=lab.play(side,side,120,seed)
    f=np.frombuffer(F,dtype=lab.Frame)
    rows=[]
    for team in (0,1):
        events=[e for e in E if e.t>15 and e.who>=0 and e.who//11==team]
        shots=[e for e in events if e.what==1 and e.kind==5]
        goals=sum(e.t>15 and e.what==8 and e.to==team for e in E)
        ball=np.stack((f['bx'],f['by']),axis=1)
        attack=(f['side']==team)&(f['t']>15)
        distance=ball[:,0] if team else 105-ball[:,0]
        rows.append([seed,candidate,team,int(team==candidate),attack.sum()/10,(attack&(distance<35)).sum()/10,len(shots),goals,sum(e.what==4 for e in events),sum(e.what==5 for e in events)])
    return rows
if __name__=='__main__':
    lab.lib()
    all_rows=lab.many([(mixed,seed,team) for seed in range(9475001,9475065) for team in (0,1)])
    with open(sys.argv[3],'w') as file:
        w=csv.writer(file,lineterminator='\n')
        w.writerow('seed candidate_side side candidate possession_s attacking_third_s shots goals tackles beaten'.split())
        for rows in all_rows:w.writerows(rows)
