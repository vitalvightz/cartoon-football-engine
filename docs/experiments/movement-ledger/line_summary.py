"""Keep all detector flags, then describe nested checks on those same incidents."""
from pathlib import Path
import numpy as np,csv,sys
def flags(file):
    results=np.zeros((320,7),dtype=int)
    for r in csv.DictReader(open(file)):
        player=float(r['ahead_m'])>0
        touch=int(r['holder']) or int(r['next_touch'])
        confirmed=player and touch
        shot=int(r['shot'])
        goal=int(r['goal'])
        results[int(r['seed'])-9327101]+=[1,player,confirmed,shot,goal,confirmed and shot,confirmed and goal]
    return results
if __name__=='__main__':
    a,b=map(flags,sys.argv[1:])
    label=Path(sys.argv[2]).stem.removeprefix('line-')
    assert a[:,0].sum()==108
    if label=='support':assert b[:,0].sum()==224
    with open(Path(sys.argv[2]).with_name('matches-'+label+'.csv')) as f:
        counts={int(r['seed']):int(r['behind']) for r in csv.DictReader(f)}
    assert len(counts)==320 and all(counts[9327101+i]==v for i,v in enumerate(b[:,0]))
    idx=np.random.default_rng(9327101).integers(320,size=(10000,320))
    print(f'flags,accepted,{label},change,low95,high95')
    for i,name in enumerate('all player_beyond player_beyond_and_touch shot goal confirmed_shot confirmed_goal'.split()):
        d=b[:,i]-a[:,i]
        print(name,a[:,i].sum(),b[:,i].sum(),d.sum(),*np.quantile(d[idx].sum(axis=1),[.025,.975]),sep=',')
