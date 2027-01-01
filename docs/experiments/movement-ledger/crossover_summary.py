"""Report matched differences, retaining both legs for each bootstrapped seed."""
import csv,sys
import numpy as np
with open(sys.argv[1]) as f:
    rows=list(csv.reader(f))
header=rows.pop(0)
x=np.asarray(rows,float).reshape(-1,2,2,len(header))
assert len(x)==64 and np.all(x[:,0,0,0]==np.arange(9475001,9475065))
assert np.all(x[:,:,:,0]==x[:,:1,:1,0])
assert np.all(x[:,:,:,3]==np.eye(2))
names=header[4:]
control=x[:,0,1,4:]+x[:,1,0,4:]
candidate=x[:,0,0,4:]+x[:,1,1,4:]
rng=np.random.default_rng(9475001)
idx=rng.integers(len(x),size=(10000,len(x)))
ci=np.quantile((candidate-control)[idx].sum(1),[.025,.975],axis=0)
print('metric,accepted,candidate,change,low95,high95')
for i,key in enumerate(names):
    print(key,*np.round([control[:,i].sum(),candidate[:,i].sum(),(candidate-control)[:,i].sum(),*ci[:,i]],3),sep=',')
