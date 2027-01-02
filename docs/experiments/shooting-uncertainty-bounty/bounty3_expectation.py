"""Offline mathematical diagnostic, no simulation or runtime changes.
Existing shot keeper openness is 1-.8*sigmoid((cover-abs(lateral offset))/.5).
Use the existing scalar per-axis position variance propagated to release.
Compare expectation under a normal lateral error with cheap approximations.
"""
import json,math,glob,numpy as np
from scipy.special import expit,ndtr
from scipy.integrate import quad
from numpy.polynomial.hermite import hermgauss
from pathlib import Path
S=.5
# old kernel; this is the literal existing sigmoid body protection.
def old(off,cover):return expit((cover-abs(off))/S)
def exact(off,cover,var):
 if var<=0:return old(off,cover)
 sd=math.sqrt(var)
 # integrate normal density, splitting kink at signed position=0.
 x=-off/sd
 fun=lambda z:old(off+sd*z,cover)*math.exp(-z*z/2)/math.sqrt(2*math.pi)
 return quad(fun,-12,min(12,max(-12,x)),epsabs=1e-11)[0]+quad(fun,min(12,max(-12,x)),12,epsabs=1e-11)[0]
def gh(off,cover,var,n):
 q,w=hermgauss(n);return np.dot(w,old(off+np.sqrt(2*var)*q,cover))/np.sqrt(np.pi)
def naive(off,cover,var):
 # logistic slope variance addition, preserving original kernel at zero.
 return expit((cover-abs(off))/math.sqrt(S*S+3*var/math.pi**2))
def bilateral(off,cover,var):
 # variance-matched logistic convolution; finite interval, does not preserve old zero exactly.
 scale=math.sqrt(S*S+3*var/math.pi**2)
 return expit((cover-off)/scale)-expit((-cover-off)/scale)
# Alternative cheap finite interval approximation: uniform positional error of
# equal variance. Integrates the original abs logistic exactly for that assumed
# distribution; not Gaussian, included only to check whether approximation is viable.
def uniform(off,cover,var):
 if var<=1e-12:return old(off,cover)
 h=math.sqrt(3*var)
 # primitive of logistic((cover-|x|)/S), continuous across 0.
 def primitive(x):
  a=abs(x);v=S*(np.logaddexp(0,cover/S)-np.logaddexp(0,(cover-a)/S))
  return math.copysign(v,x)
 return (primitive(off+h)-primitive(off-h))/(2*h)
F=dict(gh3=lambda x,c,v:gh(x,c,v,3),gh5=lambda x,c,v:gh(x,c,v,5),gh7=lambda x,c,v:gh(x,c,v,7),gh9=lambda x,c,v:gh(x,c,v,9),naive=naive,bilateral=bilateral,uniform=uniform)
# Cover ranges follow existing shot model exactly (1..2.6); variance chosen for
# mathematical diagnostic and actual examples only, never thresholds in runtime.
rows=[]
for off in np.linspace(0,10,41):
 for cover in (1,1.6,2.6):
  for var in (.0,.01,.25,1,2,4,9,16,36):
   p=exact(off,cover,var);rows.append(dict(off=off,cover=cover,var=var,exact=p,**{k:f(off,cover,var)for k,f in F.items()}))
def score(rows):
 for k in F:
  e=np.array([q[k]-q['exact']for q in rows]);print(k,'mean abs',float(np.mean(abs(e))),'max',float(max(abs(e))),'RMSE',float(np.sqrt(np.mean(e*e))),'bias',float(e.mean()))
print('all grid');score(rows)
for v in (0,.25,1,2,4,9,36):
 print('variance',v);score([q for q in rows if q['var']==v])
actual=[]
for f in sorted(glob.glob('ordinary-long-8600*.json')):
 for a,b in zip((z:=json.load(open(f)))[::2],z[1::2]):
  o=next(q for q in a['options']if q[0]==5);origin=np.array(a['ball']);ray=np.array([105,o[3]])-origin;ray/=np.linalg.norm(ray)+1e-3
  pos=np.array(a['forecast'][11]);q=pos-origin;along=float(q@ray);off=float(q[0]*ray[1]-q[1]*ray[0]);covers=1+np.clip((along/24-.24)*6,0,1.6)
  keeper=a['memory'][11];t=max(0,a['t']-keeper[4]);C=4*(1-math.exp(-t/4)); # observed memory propagated to current, actual Notes.unsure is authoritative current SD.
  # process noise for release: use exact covariance source formulas and .15s release.
  # Need reconstruct drift rate from observed memory ball distance, same sight wanders.
  fade=math.exp(-t/4);qproc=1+3.5*math.exp(-math.dist(keeper[:2],a['ball'])/10)
  both=(keeper[6]+keeper[7]*C)*fade+.5*qproc*C*C
  dv=keeper[7]*fade*fade+.5*qproc*4*(1-fade*fade)
  ahead=.15;on=4*(1-math.exp(-ahead/4))
  var=a['unsure'][11]**2+2*on*both+on*on*dv+.6*ahead*ahead*math.sqrt(ahead)
  val=exact(off,float(covers),var);actual.append(dict(seed=int(f.split('-')[-1].split('.')[0]),t=a['t'],age=a['age'][11],off=off,cover=float(covers),var=var,exact=val,**{k:f(off,float(covers),var)for k,f in F.items()}))
print('actual shot covariance contexts');score(actual)
Path('bounty3-uncertainty-expectation.json').write_text(json.dumps(dict(grid=rows,actual=actual),indent=2))
