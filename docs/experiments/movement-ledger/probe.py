"""Read-only approach comparisons. Run against a copy with probe.inc inserted before the explanation in without_it."""
import csv,sys,os
from pathlib import Path
import numpy as np
from practice import lab
root=Path(__file__).resolve().parent
out=Path(sys.argv[1])
fields='brain t slot seen x y vx vy bx by rx ry spread future offer'.split()+[a+b for a in ('alt_','chosen_') for b in 'kind x y pace raw gain price effort'.split()]+['current']
def run(seed):
    log=out/(str(seed)+'.log')
    log.write_text('')
    os.environ['PRESSURE_LOG']=str(log)
    team=lab.side(level=75,formation='4-3-3')
    F,T,E,_=lab.play(team,team,120,seed)
    f=np.frombuffer(F,dtype=lab.Frame)
    xy=np.stack((f['x'],f['y']),axis=2)
    b=np.stack((f['bx'],f['by']),axis=1)
    who={(seed*1000003+i*7919+1)%2**32:i for i in range(22)}
    result=[]
    for r in csv.DictReader(open(log),fieldnames=fields):
        i=who[int(r['brain'])]; t=float(r['t']); side=i//11
        ix=int(round(10*t))
        if ix>=len(f):continue
        holder=int(f['holder'][ix])
        if holder<0 or holder//11==side or (holder+11*side)%22!=int(r['seen']):continue
        close=np.linalg.norm(xy[ix,side*11+1:side*11+11]-b[ix],axis=1)
        if close.argmin()+1!=i%11 or float(r['bx'])>52.5:continue
        row=[seed,i,round(float(min(close)),3),*r.values()]
        result.append(row)
    a=next(r for r in csv.DictReader(open(root/'matches-support.csv')) if int(r['seed'])==seed)
    for col,what in [('goal',8),('tackled',4),('beaten',5),('offside',11)]:
        assert int(a[col])==sum(e.t>15 and e.what==what for e in E),(col,seed)
    log.unlink()
    return result
if __name__=='__main__':
    out.mkdir(exist_ok=True)
    flags=list(csv.DictReader(open(root/'line-support.csv')))
    seeds=sorted(set(int(r['seed']) for r in flags if float(r['ahead_m'])>0 and (int(r['holder']) or int(r['next_touch'])) and int(r['shot'])))
    lab.lib()
    rows=lab.many([(run,s) for s in seeds])
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow(['seed','who','actual_gap',*fields])
    for z in rows:w.writerows(z)
