"""Keep all detector flags, then describe nested checks on those same incidents."""
from pathlib import Path
import numpy as np,csv,sys
def flags(file,first):
    results=np.zeros((105 if first==9734101 else 320,7),dtype=int)
    for r in csv.DictReader(open(file)):
        player=float(r['ahead_m'])>0
        touch=int(r['holder']) or int(r['next_touch'])
        confirmed=player and touch
        shot=int(r['shot'])
        goal=int(r['goal'])
        results[int(r['seed'])-first]+=[1,player,confirmed,shot,goal,confirmed and shot,confirmed and goal]
    return results
if __name__=='__main__':
    control,candidate=map(Path,sys.argv[1:])
    first=9627101 if control.stem=='line-fresh-control' else 9327101
    if control.stem=="line-cover-control": first=9734101
    a,b=flags(control,first),flags(candidate,first)
    label=candidate.stem.removeprefix('line-')
    if first==9327101:assert a[:,0].sum()==108
    if label=='support':assert b[:,0].sum()==224
    for path,series in [(control,a),(candidate,b)]:
        name=path.name.removeprefix('line-')
        with open(path.with_name(name if first!=9327101 else 'matches-'+name)) as f:
            counts={int(r['seed']):int(r['behind']) for r in csv.DictReader(f)}
        assert len(counts)==len(series) and all(counts[first+i]==v for i,v in enumerate(series[:,0]))
    idx=np.random.default_rng(9327101).integers(len(a),size=(10000,len(a)))
    print(f'flags,accepted,{label},change,low95,high95')
    for i,name in enumerate('all player_beyond player_beyond_and_touch shot goal confirmed_shot confirmed_goal'.split()):
        d=b[:,i]-a[:,i]
        print(name,a[:,i].sum(),b[:,i].sum(),d.sum(),*np.quantile(d[idx].sum(axis=1),[.025,.975]),sep=',')
