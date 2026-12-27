"""Does the simulation still play out exactly as before?  Run from the repository root.

    python3 tools/checks/same.py record OUT.json     # before a change
    python3 tools/checks/same.py compare OUT.json    # after it: names every run that differs

For changes that should move code without altering play. Fixed seeds: whole
statistical matches, shadowed matches, short physical runs in each scenario, and
body scenes with the connected body on. About a minute on four cores."""
import hashlib,json,os,random,sys,time
from dataclasses import fields, is_dataclass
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
TRACE_VERSION = 2

def trace_value(value):
    if is_dataclass(value):
        return {'$type': type(value).__qualname__, **{f.name: trace_value(getattr(value, f.name)) for f in fields(value)}}
    if isinstance(value, dict) and all(isinstance(k, str) for k in value):
        return {k: trace_value(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return {'$type': type(value).__name__, **{str(i): trace_value(v) for i, v in enumerate(value)}}
    return repr(value)

def scene_trace(name):
    """Full recorded scene frames, only on explicit diagnostic request."""
    import scenes
    return [dict(time=repr(t), players={str(k): trace_value(p) for k,p in players.items()},
                 ball=trace_value(ball)) for t,players,ball in scenes.SCN[name][3]()]

def differences(before, after, path=''):
    if isinstance(before, dict) and isinstance(after, dict):
        for key in sorted(before.keys() | after.keys()):
            field = f'{path}.{key}' if path else key
            if key not in before or key not in after:
                yield field, before.get(key, '<missing>'), after.get(key, '<missing>')
            else:
                yield from differences(before[key], after[key], field)
    elif before != after:
        yield path, before, after

def compare_trace(before, after, details=False):
    if not before or not after:
        print('Invalid comparison: empty trace')
        return True
    for index, (old, new) in enumerate(zip(before, after)):
        changes = differences(old, new)
        difference = next(changes, None)
        if difference is not None:
            field, base, candidate = difference
            print(f'First differing frame {index} (time {old["time"]} s): {field}')
            print(f'Base: {base}\nCandidate: {candidate}')
            if details:
                for field, base, candidate in changes:
                    print(f'{field}: {base} -> {candidate}')
            return True
    if len(before) != len(after):
        print(f'First missing frame {min(len(before), len(after))}: {len(before)} vs {len(after)} frames')
        return True
    print('All recorded frames identical')
    return False

if __name__=='__main__':
    mode,path=sys.argv[1:3]
    if mode in ('trace-record', 'trace-compare'):
        name = sys.argv[3]
        details = sys.argv[4:] == ['--details']
        if sys.argv[4:] and (mode != 'trace-compare' or not details):
            sys.exit('Usage: trace-record|trace-compare FILE SCENE [--details]')
        if mode == 'trace-record':
            with open(path, 'w') as out: json.dump(dict(version=TRACE_VERSION, scene=name, frames=scene_trace(name)), out)
            sys.exit(0)
        with open(path) as source: before = json.load(source)
        if before.get('version') != TRACE_VERSION: sys.exit('Incompatible trace format; record a new baseline')
        if before['scene'] != name: sys.exit('Baseline scene does not match')
        sys.exit(compare_trace(before['frames'], scene_trace(name), details))
    with ProcessPoolExecutor(4,max_tasks_per_child=1) as pool: now={name:rest for name,*rest in pool.map(one,RUNS)}
    if mode=='record':
        for name,(_,size,took,short) in now.items(): print(name,size,f'{took}s',short)
        json.dump({name:rest[0] for name,rest in now.items()},open(path,'w'),indent=1)
    else:
        was=json.load(open(path)); bad=[name for name in was if name not in now or now[name][0]!=was[name]]
        for name in bad: print('DIFFERS',name,now.get(name,['','','',''])[3])
        print(f'{len(was)-len(bad)} of {len(was)} the same, {sum(rest[2] for rest in now.values()):.0f}s of work')
        sys.exit(bool(bad))
