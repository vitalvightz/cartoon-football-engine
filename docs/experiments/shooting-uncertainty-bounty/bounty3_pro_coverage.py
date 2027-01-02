"""Independent hindsight diagnostic, not player access to future positions.
Compare mean-only keeper protection and uncertainty expectation to the actual tracked release location
for a fixed aim at the same player thought. No arbitrary shooting target.
"""
import json,gzip,glob,math,contextlib,io,numpy as np
with contextlib.redirect_stdout(io.StringIO()):from bounty3_two_axis import coverage
def release_variance(a):
    keeper=a['memory'][11];t=max(0,a['t']-keeper[4]);C=4*(1-math.exp(-t/4));fade=math.exp(-t/4)
    qproc=1+3.5*math.exp(-math.dist(keeper[:2],a['ball'])/10)
    both=(keeper[6]+keeper[7]*C)*fade+.5*qproc*C*C
    dv=keeper[7]*fade*fade+.5*qproc*4*(1-fade*fade)
    ahead=.15;on=4*(1-math.exp(-ahead/4))
    return max(0,a['unsure'][11]**2+2*on*both+on*on*dv+.6*ahead*ahead*math.sqrt(ahead))
A=[]
for f in glob.glob('bounty3-dual-pro/*.gz'):
 a=json.load(gzip.open(f));r=a['case'];notes=a['shadow']['dual_notes'];ep=(r['event']-r['a'])/5;M=a['real']['them'];H=a['real']['holder']
 for q,b in zip(notes[::2],notes[1::2]):
  if q['t']>ep or abs(q['when'][0]-.15)>.001:continue
  old=next((o for o in b['options']if o[0]==5),None);new=next((o for o in q['options']if o[0]==5),None)
  if not old or not new:continue
  t=(q['t']+.15)*5;i=int(t);u=t-i
  if i+1>=len(M) or H[min(int(q['t']*5),len(H)-1)]!=r['k']+11 or H[i]!=r['k']+11:continue
  actual=(1-u)*np.array(M[i][0])+u*np.array(M[i+1][0]);var=release_variance(q)
  nominal,lateral,expected=coverage(q['ball'],q['forecast'][11],old[3],var)
  truth=coverage(q['ball'],actual,old[3],0)[0]
  A.append(dict(id=r['id'],t=q['t'],var=var,nominal=nominal,expected=expected,actual=truth,keeper=actual.tolist(),forecast=q['forecast'][11]))
print('same held actual player and release horizon, fixed baseline aim',len(A),'thoughts',len(set(q['id'] for q in A)),'passages')
for tag,group in [('all',A),('var>=1 descriptive',[q for q in A if q['var']>=1]),('var<1 descriptive',[q for q in A if q['var']<1])]:
 if not group:continue
 print(tag,len(group))
 for k in ('nominal','expected'):
  d=np.array([q[k]-q['actual'] for q in group]);print(k,'MAE',round(float(abs(d).mean()),5),'RMSE',round(float(np.sqrt((d*d).mean())),5),'bias',round(float(d.mean()),5))
print('improved',sum(abs(x['expected']-x['actual'])<abs(x['nominal']-x['actual']) for x in A),'worsened',sum(abs(x['expected']-x['actual'])>abs(x['nominal']-x['actual']) for x in A))
json.dump(A,open('bounty3-pro-coverage.json','w'),indent=1)
