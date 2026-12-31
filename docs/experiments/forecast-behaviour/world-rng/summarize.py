"""Compact paired statistics from native frozen event probes; no game logic."""
import csv, math, statistics as s, collections, sys
from pathlib import Path
root=Path(sys.argv[1] if len(sys.argv)>1 else '.')
def ci(a,b):
    d=[q-p for p,q in zip(a,b)];m=s.mean(d);e=1.96*s.stdev(d)/math.sqrt(len(d))
    return f'{m:+.6f} [{m-e:+.6f}, {m+e:+.6f}]'
def fmt(a):return f'{s.mean(a):.6f} ± {s.stdev(a):.6f}'
for file in ['raw.csv','stale.csv']:
    rows=list(csv.DictReader((root/file).open()))
    print(file)
    assert len(rows)==16384
    for skill in [.4,.95]:
        for receiving in [False,True]:
            rs=[r for r in rows if float(r['skill'])==skill and int(r['receiving'])==receiving]
            assert len(rs)==4096 and all(int(r['restored_equal'])==1 for r in rs)
            def f(r,p):return tuple(float(r[p+'_'+k]) for k in ('vx','vy','vz'))+(int(r[p+'_holder']),int(r[p+'_event']))
            x=[f(r,'base') for r in rs];y=[f(r,'look') for r in rs]
            print('skill',skill,'receive',receiving,'look-draws',dict(collections.Counter(r['look_draws'] for r in rs)),'restored',len(rs),'exact events changed',sum(a!=b for a,b in zip(x,y)),'categorical changes',sum(a[3:]!=b[3:] for a,b in zip(x,y)))
            if not receiving:
                for name,fn in [('angle_deg',lambda a:math.degrees(math.atan2(a[1],a[0]))),('speed_mps',lambda a:math.hypot(a[0],a[1]))]:
                    a,b=list(map(fn,x)),list(map(fn,y))
                    print(name,'mean ± SD',fmt(a),'->',fmt(b),'paired delta 95% descriptive interval',ci(a,b))
            else:
                a=[int(o[3]==9) for o in x];b=[int(o[3]==9) for o in y]
                print('held',sum(a),sum(b),'proportion delta',ci(a,b),'expected',max(.05,min(1,1.25-(20*(1.3-.6*skill)-9)/14)))
    print((root/('exact.log' if file=='raw.csv' else 'stale-exact.log')).read_text().strip())
