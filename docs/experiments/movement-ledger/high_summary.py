"""Counterfactual differences are within decision. Bootstrap whole match seeds."""
import numpy as np,sys,csv
from pathlib import Path
data=np.loadtxt(sys.argv[1],delimiter=',',skiprows=1)
assert data.shape[1]==56
seeds=data[:,0].astype(int)-9627101
assert seeds.min()>=0 and seeds.max()<105
a=data[:,8:].reshape(-1,6,8)
rng=np.random.default_rng(1008)
draw=rng.integers(105,size=(10000,105))
def agg(x):
    return np.bincount(seeds,weights=x,minlength=105)
def interval(x,mask):
    y=agg(x*mask);n=agg(mask)
    return np.round([y.sum()/n.sum(),*np.quantile(y[draw].sum(1)/n[draw].sum(1),[.025,.975])],5)
w=csv.writer(sys.stdout,lineterminator='\n')
w.writerow('group arm decisions seeds changed closer further contests mean_close delta lo hi'.split())
for name,mask in [('all',seeds>=0),('front',data[:,3]>=8),('near',data[:,5]<=3),('away',data[:,5]>3),('outfield',data[:,4]>11)]:
    for i,key in enumerate(['current','mates','marks','old_price','sprint','leak']):
        d=a[:,i,4]-a[:,0,4]
        z=a[mask,i]
        w.writerow([name,key,len(z),len(set(seeds[mask])),np.any(z[:,:4]!=a[mask,0,:4],axis=1).sum(),(d[mask]>0).sum(),(d[mask]<0).sum(),(z[:,0]==1).sum(),round(z[:,4].mean(),5),*interval(d,mask)])
# Preserve the paired action data for all switches into a contest.
with open(sys.argv[1]) as stream,open('switches105.csv','w') as dest:
    rows=csv.DictReader(stream)
    cols=rows.fieldnames[:8]+[k for k in rows.fieldnames if k.startswith(('current_','leak_'))]
    out=csv.DictWriter(dest,fieldnames=cols,extrasaction='ignore',lineterminator='\n')
    out.writeheader()
    for row in rows:
        if row['current_kind']=='0' and row['leak_kind']=='1':out.writerow(row)
