"""Engine sagittal joint curves over the gait cycle, against 28 measured runners (Fukuchi 2017)."""
import sys; from variants import *; import human
def cycles(v,which='',secs=3.,q=None):
    S=pose_series(None,'a',which,1,rows=RUNS(v,secs,q)); C={k:[] for k in('hip_flex','knee','df','pitch','sh_flex','elbow','hip_abd','trunk_fwd')}; duty=[]
    for i,s in enumerate(('left','right')):
        d=[x['down'][i] for x in S]; ic=[j for j in range(1,len(d)) if d[j] and not d[j-1]]
        for a,b in zip(ic,ic[1:]):
            duty.append(sum(d[a:b])/(b-a))
            for k in C:
                y=[x['ang'][k if k=='trunk_fwd' else (s,k)] for x in S[a:b+1]]; C[k].append(np.interp(np.linspace(0,b-a,101),range(b-a+1),y))
    return {k:np.mean(v,0) for k,v in C.items()},np.mean(duty)
_R={}
def RUNS(v,secs=3.,q=None):
    k=(v,secs,str(q))
    if k not in _R: _R[k]=run(v,secs,1.,q)
    return _R[k]
def job(a): return a,cycles(*a)
if __name__=='__main__':
    from multiprocessing import Pool
    J=[(v,w) for v in(2.5,3.5,4.5) for w in('','A','AB')]+[(1.4,''),(8.5,''),(8.5,'AB'),(1.4,'AB')]
    with Pool(4) as p: R=dict(p.map(job,J,chunksize=1))
    save(R,CACHE+'/cycles.pkl')
    for (v,w),(c,d) in R.items():
        print('%.1f km/h %-3s duty %.2f'%(3.6*v,w or 'now',d),end=' ')
        for k,j in(('hip_flex','hip'),('knee','knee'),('df','ankle')):
            y=c[k]; n=round(100*d); print('| %s IC %.0f stance %.0f..%.0f off %.0f swing %.0f..%.0f'%(j,y[0],y[:n].min(),y[:n].max(),y[n],y[n:].min(),y[n:].max()),end=' ')
            if v in(2.5,3.5,4.5): m,sd,_=human.curve(j,str(int(v*10))); print('rmse %.0f'%np.sqrt(((y-m)**2).mean()),end=' ')
        print()
    for v in(2.5,3.5,4.5):
        print('HUMAN %.1f'%v,end=' ')
        n={2.5:36,3.5:32,4.5:28}[v]
        for j in('hip','knee','ankle'): y,_,_=human.curve(j,str(int(v*10))); print('| %s IC %.0f stance %.0f..%.0f swing %.0f..%.0f'%(j,y[0],y[:n].min(),y[:n].max(),y[n:].min(),y[n:].max()),end=' ')
        print()
