"""How deep players sink into each other in the sandbox's contests, each from 24 slightly different starts: one start proves little, as a few cm change everything after.

    python3 tools/checks/overlap.py [ROOT]      # ROOT: the checkout to measure (default: this one)

Means over the starts, with the standard error of the first: seconds an arm, leg or trunk is over 3 cm in; the deepest (cm); seconds an own arm is over 3 cm in the own body; seconds touching at all; players fallen; an arm's fastest (km/h, seen 60 times a second)."""
import copy,math,os,sys
from concurrent.futures import ProcessPoolExecutor
from statistics import mean,stdev

SCENES='eng_shield','eng_jostle','eng_barge','shield_side'
STARTS=[(dx,dy) for dx in (-.06,-.03,-.01,0.,.02,.05) for dy in (-.03,-.01,0.,.02)]      # m, the second player's

def kind(x,y):
    z=x.zone+y.zone
    return 'arm' if 'arm' in z or 'hand' in z else 'leg' if any(w in z for w in ('thigh','shin','foot')) else 'trunk'

def own(arm,body,s):
    # Not the upper arm at its own shoulder.
    return 'hand' in arm.zone or not (s>.3 and arm.radius>.044 or s>0 and body.zone=='chest')

def one(job):
    scene,(dx,dy)=job
    import controls,physics as pc
    from unittest.mock import patch
    config=copy.deepcopy(controls.extract_preset_config(scene)['config']); b=config['players']['b']; b['x']+=dx; b['y']+=dy
    rows,_,_=controls.simulate_config(config); prev=None
    r={f'{k} {w}':0. for w in ('over 3 cm','deepest') for k in ('arm','leg','trunk')}|{'own arm over 3 cm':0.}|dict(touching=0.,fallen=sum(any(x[1][k].dive for x in rows) for k in 'ab'),fastest=0.)
    with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
        for t,p,_ in rows[::4]:
            A,B=(pc.body_zones(k,p[k],t) for k in 'ab'); deep=dict(arm=0.,leg=0.,trunk=0.)
            for x in A:
                for y in B:
                    for m in pc.meeting(x,y): deep[kind(x,y)]=max(deep[kind(x,y)],100*(pc.thick(x,m[0])+pc.thick(y,m[1])-m[3]))
            for k,v in deep.items(): r[k+' deepest']=max(r[k+' deepest'],v); r[k+' over 3 cm']+=(v>3)/60
            r['touching']+=(max(deep.values())>0)/60
            r['own arm over 3 cm']+=any(100*(pc.thick(x,m[0])+pc.thick(y,m[1])-m[3])>3 for Z in (A,B) for x in Z if 'hand' in x.zone or 'arm' in x.zone
                                        for y in Z if y.zone in ('torso','chest') or 'thigh' in y.zone for m in pc.meeting(x,y) if own(x,y,m[0]))/60
            arms=[z.centre for z in A+B if 'arm' in z.zone]
            if prev: r['fastest']=max(r['fastest'],3.6*60*max(map(math.dist,prev,arms)))
            prev=arms
    return r

if __name__=='__main__':
    root=os.path.abspath(sys.argv[1] if len(sys.argv)>1 else '.'); os.chdir(root); sys.argv=sys.argv[:1]; sys.path[:0]=[root,os.path.join(root,'tools','viz')]
    import native; native.library()
    with ProcessPoolExecutor(min(4,os.cpu_count())) as pool: got=list(pool.map(one,[(s,d) for s in SCENES for d in STARTS]))
    for i,scene in enumerate(SCENES):
        runs=got[i*len(STARTS):][:len(STARTS)]; print(f'{scene:12} (+-{stdev(r["arm over 3 cm"] for r in runs)/len(runs)**.5:.2f})',', '.join(f'{k} {mean(r[k] for r in runs):.2f}' for k in runs[0]))
