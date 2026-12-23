"""Does the simulation still play out exactly as before?  Run from the repository root.

    python3 tools/checks/same.py record OUT.json     # before a change
    python3 tools/checks/same.py compare OUT.json    # after it: names every run that differs

For changes that should move code without altering play. Fixed seeds: whole
statistical matches, shadowed matches, short physical runs in each scenario, and
body scenes with the connected body on. About a minute on four cores."""
import hashlib,json,os,random,sys,time
from concurrent.futures import ProcessPoolExecutor
sys.path[:0]=[os.getcwd(),os.path.join(os.getcwd(),'tools','viz')]
PHASES=('deep_build_up','midfield_possession','high_press','attacking_third','box_possession')
SCENES=('arm_shove','arm_shirt','pile','header','av_stand','sprint_clip','slip_fall','lone_trip7','lone_touch_40')
def play(seed,**how):
    import engine
    home,away=engine.fixtures()[0][seed%5]; season=engine.new()
    return engine.match(season,home,away,random.Random(seed),**how),season
def scene(name):
    import scenes
    return scenes.SCN[name][3]()[::12]
RUNS={f'{phase}':(play,(0,),dict(physical_pass_limit=1,physical_mixed_actions=True,physical_scenario=phase)) for phase in PHASES}   # slowest first
RUNS.update({'passes only':(play,(0,),dict(physical_pass_limit=3)),'match 0':(play,(0,),{}),'match 1':(play,(1,),{})})
RUNS.update({f'scene {name}':(scene,(name,),{}) for name in SCENES})
def one(name):
    make,args,how=RUNS[name]; began=time.time()
    try: got=repr(make(*args,**how))
    except Exception as error: got=f'{type(error).__name__}: {error}'
    return name,hashlib.sha256(got.encode()).hexdigest()[:16],len(got),round(time.time()-began,1),got if len(got)<300 else ''
if __name__=='__main__':
    mode,path=sys.argv[1:3]
    with ProcessPoolExecutor(4,max_tasks_per_child=1) as pool: now={name:rest for name,*rest in pool.map(one,RUNS)}
    if mode=='record':
        for name,(_,size,took,short) in now.items(): print(name,size,f'{took}s',short)
        json.dump({name:rest[0] for name,rest in now.items()},open(path,'w'),indent=1)
    else:
        was=json.load(open(path)); bad=[name for name in was if name not in now or now[name][0]!=was[name]]
        for name in bad: print('DIFFERS',name,now.get(name,['','','',''])[3])
        print(f'{len(was)-len(bad)} of {len(was)} the same, {sum(rest[2] for rest in now.values()):.0f}s of work')
        sys.exit(bool(bad))
