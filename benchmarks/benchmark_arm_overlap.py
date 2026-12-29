"""An arm pressed on somebody: joint and flesh as two springs in a row, by themselves, against the exact answer (O1 and O2, docs/TESTING_STANDARD.md).

    python benchmarks/benchmark_arm_overlap.py

The law tried: flesh pushes by how far in the arm is, and the arm is moved aside until its joint pushes as hard, no faster than GIVE_SPEED and coming
back over GIVE_BACK, as native/physics/solid.cpp moves limbs. At the hand, and halfway to the shoulder, where the joint gives a quarter as much."""
import math,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from physics.constants import ARM_FLESH,ARM_JOINT,CONTACT_DAMPING,CONTACT_STIFFNESS,GIVE_BACK,GIVE_SPEED,SETTLED_DEPTH

MASS=38.                # kg: two 76 kg bodies closing
RATES=120,240,480,960


def meets(joint,speed,hz,damped,seconds=1.2,held=None):
    """[(time, depth, push, energy)]: bodies closing at ``speed`` (m/s) onto an arm, or an arm held ``held`` (m) in."""
    dt=1/hz; means=held or 0.; v=0. if held else speed; aside=0.; rows=[]
    for tick in range(round(seconds*hz)):
        inside=max(0.,means-aside)
        push=ARM_FLESH*max(0.,inside+(CONTACT_DAMPING/CONTACT_STIFFNESS*v*min(1.,inside/SETTLED_DEPTH) if damped else 0.))
        if not held: v-=push/MASS*dt; means+=v*dt
        aside*=math.exp(-dt/GIVE_BACK); inside=means-aside
        if inside>0: aside+=min(GIVE_SPEED*dt,max(0.,inside-joint/(joint+ARM_FLESH)*means))
        rows.append(((tick+1)*dt,max(0.,means-aside),push,MASS*v*v/2+ARM_FLESH*max(0.,means-aside)**2/2+joint*aside**2/2))
    return rows


if __name__=='__main__':
    ok=True
    for name,joint in ('at the hand',ARM_JOINT),('halfway up',4*ARM_JOINT):
        whole=joint*ARM_FLESH/(joint+ARM_FLESH)
        for push in (30.,60.,120.):
            got=[1000*meets(joint,0,hz,True,held=push/whole)[-1][1] for hz in RATES]; exact=1000*push/ARM_FLESH
            good=all(abs(g/exact-1)<.05 for g in got) and (push!=120. or 17<=got[1]<=33); ok&=good
            print(f'{name}, held at {push:3.0f} N: '+', '.join(f'{g:.1f}' for g in got)+f' mm at 120/240/480/960 Hz, exact {exact:.1f}',good)
        for speed in (.5,1.,2.):
            for damped in (False,True):
                runs=[meets(joint,speed,hz,damped) for hz in RATES]; peaks=[max(r[2] for r in run) for run in runs]
                exact=speed*math.sqrt(whole*MASS); aim=peaks[-1] if damped else exact
                start=MASS*speed**2/2; left=[run[-1][3]/start for run in runs]; most=[max(r[3] for r in run)/start for run in runs]
                good=all(abs(p/aim-1)<.05 for p in peaks) and all(e<1.001 for e in left); ok&=good
                print(f'{name}, closing {speed*3.6:.1f} km/h, '+('damped' if damped else 'undamped')+': peak '+', '.join(f'{p:.0f}' for p in peaks)+f' N (exact {exact:.0f}), energy left '+', '.join(f'{e:.3f}' for e in left)+'; highest at any tick '+', '.join(f'{e:.3f}' for e in most),good)
    print('all within limits' if ok else 'NOT within limits'); sys.exit(not ok)
