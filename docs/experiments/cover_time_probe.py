"""Read-only ranks on the exact #139 sample, no brain changes or simulations."""
from pathlib import Path
from collections import Counter
import subprocess,sys
import numpy as np
from practice import real
from practice.runner_cover import sequences,group
from practice.movement_replay import _full_tracking
folder=Path(sys.argv[1]); exe=Path(sys.argv[2]).resolve()
stretches=list(real.real(_full_tracking(folder)))
rows=list(sequences(stretches));np.random.default_rng(53033).shuffle(rows);samples=rows[:96]
# Shape-free positions suffice for this relative rank probe; actual perception unavailable.
inputs=[]; eligible=[]; rejected=[]
for ix,(identity,defence,attack,ball,pair,runner,holder,velocity) in enumerate(samples):
    half,side,start=identity
    p,b=real.mine(*stretches[half][:2],side)
    # Full 11v11 windows; use past-only .4 s finite difference for runner.
    vr=(p[start,1,runner]-p[start-2,1,runner])/.4
    if not np.isfinite(velocity[1:]).all() or not np.isfinite(vr).all():
        rejected.append(ix); continue
    eligible.append(ix)
    on=4*(1-np.exp(-.25)); loc=attack[0,runner]+vr*on
    d=np.linalg.norm(loc-np.array([0,34]))+.1
    f=min(2.,d)/d; target=loc+(np.array([0,34])-loc)*f
    for pos,vel in zip(defence[0,1:],velocity[1:]):inputs.append([*pos,*vel,*target,0])
raw='\n'.join(' '.join(map(str,row)) for row in inputs)+'\n'
out=subprocess.run([str(exe)],input=raw,text=True,check=True,capture_output=True).stdout
values=np.full((96,10,4),np.nan); values[eligible]=np.array([[float(x) for x in s.split()] for s in out.splitlines()]).reshape(len(eligible),10,4)
print('samples',len(rows),len(samples),'eligible',len(eligible),'excluded seed indices',rejected,'points',len(inputs),'same seed and sample as #139')
for label,select in [('all',np.ones(96,bool)),('quiet',np.array([group(r)[2] for r in samples])),('moving',np.array([not group(r)[2] for r in samples]))]:
    select=select & np.isin(np.arange(96),eligible); n=int(select.sum()); print(label,n)
    for subset in ('pair','all10'):
        mismatches=[]; mismatches_future=[]; gain_now=[]; gain_future=[]; capped=[]; cap_gain=[]
        for k,r in enumerate(samples):
            if not select[k]:continue
            v=values[k]; opts=np.array(r[4])-1 if subset=='pair' else np.arange(10)
            v=v[opts]; nearest=v[:,0].argmin(); fast=v[:,1].argmin(); predicted=v[:,2].argmin()
            if nearest!=fast:mismatches.append(k); gain_now.append(v[nearest,1]-v[fast,1])
            if nearest!=predicted:mismatches_future.append(k);gain_future.append(v[nearest,2]-v[predicted,2])
        print(subset,'distance vs earliest now',len(mismatches),'mean savings',round(np.mean(gain_now),3) if gain_now else 0,'> .25s',sum(x>.25 for x in gain_now),'projected distance vs time at same projected state',len(mismatches_future),'mean',round(np.mean(gain_future),3) if gain_future else 0,'> .25s',sum(x>.25 for x in gain_future))
        print('  conservative max(distance,equivalent time distance): changed',len(capped),'mean time difference',round(np.mean(cap_gain),3) if cap_gain else 0,'negative',sum(x<0 for x in cap_gain))
        if label=='all' and subset=='pair':
            for k in sorted(mismatches_future,key=lambda i: values[i,np.array(samples[i][4])-1,2].max()-values[i,np.array(samples[i][4])-1,2].min(),reverse=True)[:3]: print('sample',53034+k,samples[k][0],'pair',samples[k][4], 'distance, time now, time forecast, timing spread',values[k,np.array(samples[k][4])-1].round(3).tolist())
