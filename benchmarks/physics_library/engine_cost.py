"""What the engine's own tick costs on this machine, by the wall clock that runtime_cost.py times the libraries with -> results/engine_cost.json

    py -3.12 benchmarks/physics_library/engine_cost.py          # about half a minute, nothing else running

The scenes are tools/checks/cost.py's. That tool's CPU clock moves in steps of 15.6 ms on Windows, far too coarse for a tick; and it scales by a fixed piece
of work, which would make its numbers no match for the libraries'. Both are left out here."""
import json,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent; sys.path[:0]=[str(HERE.parents[1]),str(HERE.parents[1]/'tools'/'checks')]
import cost
took=[]
class Clock: process_time=staticmethod(time.perf_counter)
class Mean:
    @staticmethod
    def mean(costs): took[:]=costs; return sum(costs)/len(costs)
cost.time,cost.st,cost.CHUNK,cost.reference=Clock,Mean,1,lambda: cost.REFERENCE       # each tick by itself, in plain ms

if __name__=='__main__':
    out={}
    for name,run in {'22 apart':lambda: cost.spread(22,600),'11 pairs pressed':lambda: cost.pairs(11,300),'22 for one spot':lambda: cost.crowd(22,150)}.items():
        runs=[]
        for _ in range(3): end=run()['end']; t=sorted(took); runs.append(dict(ticks=len(t),mean_ms=sum(t)/len(t),median_ms=t[len(t)//2],p99_ms=t[len(t)*99//100],end=end))
        out[name]=dict(min(runs,key=lambda r: r['median_ms']),same_end=len({r['end'] for r in runs})==1); print(name,{k:round(v,3) if isinstance(v,float) else v for k,v in out[name].items()},flush=True)
    (HERE/'results'/'engine_cost.json').write_text(json.dumps(out))
