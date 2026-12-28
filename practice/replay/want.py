import sys; sys.path[:0]=['/home/user/cartoon-football-engine']
import numpy as np
from practice import lab
def one(seed,weights={},sw={}):
    A=dict(level=75,formation='4-3-3'); H=lab.side(**A); F,T,E,c=lab.play(H,H,120,seed,weights=weights,**sw)
    f=np.frombuffer(F,dtype=lab.Frame); t=np.frombuffer(T,dtype=lab.Thought); dx=np.array(H.plan.without.dx); hz=1/(f['t'][1]-f['t'][0]); R=[]
    for q in t:
        i=q['who']; k=i%11
        if q['t']<15 or k==0 : continue
        j=int(round((q['t']-f['t'][0])*hz)); 
        if j>=len(f) or j<3*hz: continue
        fr=f[j]; s=i//11
        if fr['side']!=1-s: continue
        X=lambda x: x if s==0 else 105-x
        b=X(fr['bx']); 
        if not 20<b<45: continue
        b0=X(f[int(j-3*hz)]['bx']); x=X(fr['x'][i]); us=[X(fr['x'][s*11+m]) for m in range(1,11)]
        held=0; a=j
        while a>0 and f[a]['side']==1-s and held<40: a-=1; held+=1/hz
        c=q['chose']
        R.append((k,b,(b0-b)/3*3.6,held,x,q['place_x'],c['x'],c['kind'],q['side_on_ball'],.6*b+8+dx[k],c['gain'],c['price'],c['effort'],q['stay']['worth'],c['worth'],np.mean(us),c['pace'],q['sees'][44]/10,X(fr['y'][i]) ,q['place_y'],c['y'],x))
    return np.array(R,float)
def show(R):
    kind=R[:,7]==0; line=lambda n,m: print(f'{n:34} n={m.sum():6} ball {R[m,1].mean():5.1f} he is {np.mean(R[m,4]-R[m,1]):6.1f}  his place {np.mean(R[m,5]-R[m,1]):6.1f}  heads for {np.mean(R[m,6]-R[m,1]):6.1f}  where real sides settle {np.mean(R[m,9]-R[m,1]):6.1f}   believes attack is ours {np.mean(R[m,8]>0):.2f}  goes for ball {np.mean(R[m,7]==1):.2f} pace {R[m&kind,16].mean():.2f}')
    al=np.ones(len(R),bool); line('all',al)
    for lo,hi in ((-99,3),(3,14),(14,99)): line(f'ball nearer at {lo}..{hi} km/h',(R[:,2]>=lo)&(R[:,2]<hi))
    slow=R[:,2]<3
    for n,ks in (('back four',(1,2,3,4)),('midfield',(5,6,7)),('forwards',(8,9,10))): line('slow ball: '+n,slow&np.isin(R[:,0],ks))
    for lo,hi in ((0,2),(2,6),(6,12),(12,40)): line(f'slow ball, {lo}-{hi} s since won',slow&(R[:,3]>=lo)&(R[:,3]<hi))
if __name__=='__main__':
    lab.lib(); show(np.concatenate(lab.many([(one,120001+s) for s in range(48)])))
