"""How deep players sink into each other in the sandbox's contests, each from eight slightly different starts: one start proves little, as a few cm change everything after.

    python3 tools/checks/overlap.py [ROOT]      # ROOT: the checkout to measure (default: this one)

Means over the starts: seconds an arm, leg or trunk is over 3 cm in; the deepest (cm); seconds touching at all; players fallen; an arm's fastest (km/h, seen 60 times a second)."""
import copy,math,os,sys
from concurrent.futures import ProcessPoolExecutor
from statistics import mean

SCENES='eng_shield','eng_jostle','eng_barge','shield_side'
STARTS=(0,0),(.03,0),(-.03,0),(0,.02),(0,-.02),(.06,.01),(-.06,-.01),(.02,-.03)      # m, the second player's

def kind(x,y):
    z=x.zone+y.zone
    return 'arm' if 'arm' in z or 'hand' in z else 'leg' if any(w in z for w in ('thigh','shin','foot')) else 'trunk'

def one(job):
    scene,(dx,dy)=job
    import controls,physics as pc
    from unittest.mock import patch
    config=copy.deepcopy(controls.extract_preset_config(scene)['config']); b=config['players']['b']; b['x']+=dx; b['y']+=dy
    rows,_,_=controls.simulate_config(config); prev=None
    r={f'{k} {w}':0. for w in ('over 3 cm','deepest') for k in ('arm','leg','trunk')}|dict(touching=0.,fallen=sum(any(x[1][k].dive for x in rows) for k in 'ab'),fastest=0.)
    with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
        for t,p,_ in rows[::4]:
            A,B=(pc.body_zones(k,p[k],t) for k in 'ab'); deep=dict(arm=0.,leg=0.,trunk=0.)
            for x in A:
                for y in B:
                    for m in pc.meeting(x,y): deep[kind(x,y)]=max(deep[kind(x,y)],100*(pc.thick(x,m[0])+pc.thick(y,m[1])-m[3]))
            for k,v in deep.items(): r[k+' deepest']=max(r[k+' deepest'],v); r[k+' over 3 cm']+=(v>3)/60
            r['touching']+=(max(deep.values())>0)/60
            arms=[z.centre for z in A+B if 'arm' in z.zone]
            if prev: r['fastest']=max(r['fastest'],3.6*60*max(map(math.dist,prev,arms)))
            prev=arms
    return r

if __name__=='__main__':
    root=os.path.abspath(sys.argv[1] if len(sys.argv)>1 else '.'); os.chdir(root); sys.argv=sys.argv[:1]; sys.path[:0]=[root,os.path.join(root,'tools','viz')]
    import native; native.library()
    with ProcessPoolExecutor(min(4,os.cpu_count())) as pool: got=list(pool.map(one,[(s,d) for s in SCENES for d in STARTS]))
    for i,scene in enumerate(SCENES):
        runs=got[i*len(STARTS):][:len(STARTS)]; print(f'{scene:12}',', '.join(f'{k} {mean(r[k] for r in runs):.2f}' for k in runs[0]))
