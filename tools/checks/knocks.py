import sys as _sys; _sys.path[:0]=[__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))),__import__('os').path.dirname(__import__('os').path.abspath(__file__)),__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../viz']
import sys,math; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))))
from concurrent.futures import ProcessPoolExecutor
from tests import test_contacts
def one(a):
    v,bal=a; T=test_contacts.PlayerContactTests('test_a_fall_and_getting_up_are_continuous')
    r=T.player(20.,34.,5.,0.,(60.,34.),balance=bal); m=T.player(22.6,34.-.9-v*.5,5.,v,(22.6,60.),math.pi/2)
    m=T.player(20.,34.-.6-v*.4,5.,v,(60.,34.-.6-v*.4+v*8),math.atan2(v,5.))
    rows=T.run_pair(r,m,2.); worst=0; fell=None; back=None; drift=0
    for t,p,_ in rows:
        q=p['a']
        if q.dive and not fell: fell=t
        if not q.dive: worst=max(worst,q.imbalance)
        if worst>.05 and not fell and back is None and q.imbalance<.02 : back=t
        if worst>.05 and q.imbalance>.05: back=None
    return a,worst,fell,back,rows[-1][1]['a'].position[1]-34
if __name__=='__main__':
    with ProcessPoolExecutor(2) as e:
        for a,w,f,b,d in e.map(one,[(v,b) for v in(.5,1.,2.,3.,4.) for b in (35,90)]): print('knock %.1f m/s sideways, balance %d: off balance %.0f%%, %s, pushed %.1f m'%(*a,100*w,'FELL %.2f'%f if f else 'recovered at %s'%(b and round(b,2)),d))
