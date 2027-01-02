"""Offline expected existing shot kernel, not a production model.
Treat existing per-axis forecast variance as isotropic Gaussian uncertainty.
Integrate the exact existing lane obstruction before selecting any aim.
No oracle re-aiming within individual possible keeper positions.
Unbounded Gaussian is a mathematical reference, not an established football-position distribution.
"""
import glob,json,math,numpy as np
from scipy.special import expit,roots_legendre
from statistics import mean
from pathlib import Path
N,W=roots_legendre(40)
def normal_nodes(breaks):
    breaks=sorted(set([-9.,9.]+[float(q) for q in breaks if -9<q<9]))
    zz=[];ww=[]
    for a,b in zip(breaks,breaks[1:]):
        z=(a+b)/2+(b-a)/2*N
        zz.extend(z);ww.extend(W*(b-a)/2*np.exp(-z*z/2)/math.sqrt(2*math.pi))
    return np.array(zz),np.array(ww)
def components(ball,keeper,aim):
    dx,dy=105-ball[0],aim-ball[1];length=math.hypot(dx,dy)+.001
    q=np.asarray(keeper)-ball
    return (q[0]*dx+q[1]*dy)/length,(q[0]*dy-q[1]*dx)/length,length,math.hypot(dx,dy)/length
def kernel(a,o,L):
    c=1+np.clip((a/24-.24)*6,0,1.6)
    return np.where((a>=.3)&(a<=L+1),expit((c-np.abs(o))/.5),0)
def coverage(ball,keeper,aim,v):
    a,o,L,k=components(ball,keeper,aim)
    nominal=float(kernel(a,o,L))
    if v<=0: return nominal,nominal,nominal
    sd=math.sqrt(v)*k
    # Break where keeper lies outside actual ray, dive width changes or abs() has its kink.
    za,wa=normal_nodes([(q-a)/sd for q in (.3,L+1,.24*24,(.24+1.6/6)*24)])
    zo,wo=normal_nodes([-o/sd])
    lateral=float(kernel(a,o+sd*zo,L)@wo)
    full=float(wa@kernel((a+sd*za)[:,None],(o+sd*zo)[None,:],L)@wo)
    return nominal,lateral,full
def target(ball,aim,finishing=.75,hurry=0):
    d=math.dist(ball,(105,34));ang=.12+.24*(1-finishing)+.10*hurry
    dx=105-ball[0];length=math.dist(ball,(105,aim))+.001
    spread=ang*d*min(4,length/max(dx,1));offset=abs(aim-34)
    return np.clip(expit(1.7*(3.66-offset)/spread)+expit(1.7*(3.66+offset)/spread)-1,0,1)/(1+.25*ang*ang*d*d)
examples=[]
for ky in (34,39,43):
 for v in (0,.25,4,16,36):
  values=[]
  for aim in (31.1,32.6,35.4,36.9):
   cov=coverage((80,34),(100,ky),aim,v)
   values.append((aim,*[float(target((80,34),aim)*(1-.8*c)) for c in cov]))
  best=[max(values,key=lambda q:q[i]) for i in (1,2,3)]
  examples.append(dict(keeper_y=ky,var=v,nominal=best[0][1],expected_lateral=best[1][2],expected_both=best[2][3],nominal_aim=best[0][0],expected_aim=best[2][0]))
  print('simple',ky,v,'nominal',round(best[0][1],6),'E lateral',round(best[1][2],6),'E both',round(best[2][3],6), 'aim',best[0][0],best[2][0])
variances={(r['seed'],r['t']):r['var'] for r in json.load(open('bounty3-uncertainty-expectation.json'))['actual']}
actual=[]
for f in sorted(glob.glob('ordinary-long-8600*.json')):
 seed=int(f.split('-')[-1].split('.')[0]);records=json.load(open(f))
 for a in records[::2]:
  o=next(q for q in a['options'] if q[0]==5);v=variances[seed,a['t']]
  nom,lat,full=coverage(a['ball'],a['forecast'][11],o[3],v)
  raw=o[6]+1.006*o[4]*((1-.8*full)/(1-.8*nom)-1)
  alt=max(q[6] for q in a['options'] if q[0]!=5)
  actual.append(dict(seed=seed,t=a['t'],var=v,mean_cover=nom,lateral_cover=lat,both_cover=full,raw=o[6],fixed_aim_expected_raw=raw,alternative=alt))
  print('actual',seed,round(a['t'],3),'coverage',*[round(x,3) for x in (nom,lat,full)],'raw',round(o[6],5),'expected same lane',round(raw,5),'best other',round(alt,5))
print('actual longitudinal approximation MAE',mean(abs(q['both_cover']-q['lateral_cover']) for q in actual),'max',max(abs(q['both_cover']-q['lateral_cover']) for q in actual))
print('raw best',sum(q['raw']>=q['alternative'] for q in actual),'fixed aim expected best',sum(q['fixed_aim_expected_raw']>=q['alternative'] for q in actual),'from',len(actual),'thoughts; alternative aims not reoptimized')
Path('bounty3-two-axis.json').write_text(json.dumps(dict(examples=examples,actual=actual),indent=2))
