"""Ratios cluster means by paired seed including starts without qualifying receipts."""
import numpy as np,sys,csv
def totals(path,retain):
    data=np.loadtxt(path,delimiter=',',skiprows=1)
    if retain is not None:data=data[data[:,4]==retain]
    seed=data[:,0].astype(int)-9734101
    assert seed.min()>=0 and seed.max()<105
    return np.stack([np.bincount(seed,weights=v,minlength=105) for v in
        (np.ones(len(seed)),data[:,7],data[:,8],data[:,9],data[:,10],data[:,11],data[:,8]<=3)],axis=1)
idx=np.random.default_rng(9734101).integers(105,size=(10000,105))
w=csv.writer(sys.stdout,lineterminator='\n')
w.writerow('ownership metric control late change low95 high95'.split())
for label,retain in [('all',None),('same',1),('changed',0)]:
    a,b=[totals(path,retain) for path in sys.argv[1:]]
    for i,key in enumerate('count early touch same_defender toward receipt_x within3'.split()):
        def stat(x):
            v=x[:,i]
            if not i:return v.sum(),v[idx].sum(1)
            return v.sum()/x[:,0].sum(),v[idx].sum(1)/x[idx,0].sum(1)
        u,r=stat(a);v,s=stat(b)
        w.writerow([label,key,*np.round([u,v,v-u,*np.quantile(s-r,[.025,.975])],4)])
