"""Paired bootstrap. Common draws preserve correlation across the reported differences."""
import csv,sys
import numpy as np
def load(file):
    with open(file) as stream:
        return {col[0]:np.array(col[1:],float) for col in zip(*csv.reader(stream))}
if __name__=='__main__':
    a,b=map(load,sys.argv[1:])
    count=len(a['seed'])
    if count==105:assert np.array_equal(a['seed'],np.arange(9734101,9734206))
    else:assert count==320
    assert np.array_equal(a['seed'],b['seed']) and len(set(a['seed']))==count
    idx=np.random.default_rng(9327101).integers(count,size=(10000,count))
    print('Measure,Accepted,Candidate,Change,Low95,High95')
    for key in a:
        if key in ('seed','defending','seconds','losses'):continue
        denom,unit=('defending',1) if key in ('spacing','ball_gap','threat_gap') else ('losses',100) if key=='recovery' else ('pass',100) if key=='ok' else ('seconds',60 if key in ('travel','reversal') else 2700)
        def ratio(m,j):
            return unit*m[key][j].sum(axis=-1)/m[denom][j].sum(axis=-1)
        u,v=ratio(a,slice(None)),ratio(b,slice(None))
        print(key,*np.round([u,v,v-u,*np.quantile(ratio(b,idx)-ratio(a,idx),[.025,.975])],4),sep=',')
