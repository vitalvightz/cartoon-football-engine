"""Paired cluster intervals. Ratios use summed frame exposure."""
import numpy as np,sys,csv
count,first=(105,9734101) if 'cover-' in sys.argv[1] else (320,9627101)
def read(path):
    r=np.loadtxt(path,delimiter=',',skiprows=1).reshape(count,3,11)
    assert np.all(r[:,:,0]==np.arange(first,first+count)[:,None]) and np.all(r[:,:,1]==np.arange(3))
    return r[:,:,2:]
a,b=map(read,sys.argv[1:])
idx=np.random.default_rng(9627101).integers(count,size=(10000,count))
w=csv.writer(sys.stdout,lineterminator='\n')
w.writerow('third measure accepted candidate change low95 high95'.split())
for i,name in enumerate(['defensive','middle','attacking','all']):
    for col,key in enumerate('controlled_s ball_m within3_pct carrier_m retained_s closing_m advance_m other_s other_gap_m'.split()):
        def stat(data):
            v=data[:,i] if i<3 else data.sum(axis=1)
            numer=v[:,col]*(.2 if col in (0,4,7) else 100 if col==2 else 1)
            denom=np.ones(count) if col in (0,4,7) else v[:,0 if col<4 else 4 if col<7 else 7]
            return numer.sum()/denom.sum(), numer[idx].sum(axis=1)/denom[idx].sum(axis=1)
        x,u=stat(a);y,v=stat(b)
        w.writerow([name,key,*np.round([x,y,y-x,*np.quantile(v-u,[.025,.975])],4)])
