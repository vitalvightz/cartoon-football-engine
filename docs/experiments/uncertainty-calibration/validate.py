from pathlib import Path
# Load records only, do not refit after observing holdout results.
exec(Path('calibration-evidence/fit.py').read_text().split("P={3:")[0]);frozen=json.loads(Path('calibration-evidence/frozen-reference.json').read_text());coef={int(k):v for k,v in frozen['coef'].items()};fixed={int(k):v for k,v in frozen['fixed_comparator'].items()};P={3:'movement',4:'possession',5:'reception'};q=lambda a:[round(float(x),6) for x in np.quantile(a,[.1,.5,.9])] if len(a) else []

def scale(r):a,b=coef[r['purpose']];return a*r['low']+b*r['high']
def choice(r,s,skill=None):
 o=r['opts']; skill=r['skill'] if skill is None else skill; felt=o[:,3]+r['heat']*(1.5-skill)*s*o[:,4]; liked=max(range(len(o)),key=lambda i:(felt[i],o[i,4],-o[i,0]));cur=r['cur']; best=liked;doubt=r['doubt'];sure=r['sure']*math.exp((r['chosen']-r['now'])/3)
 if 0<=cur<len(o):
  doubt=doubt*(math.exp(r['doubted']-r['now']) if doubt<sure else 1)+max(0,o[liked,3]-o[cur,3])/(s+1e-6)
  if doubt<sure:best=cur
 if best!=cur:doubt=0
 return liked,best,doubt
# Verify reconstructed archive against exact recorded choose. Numeric tie cases use old logged indices.
errors=[0,0];H=[r for r in R if not r['train'] and len(r['opts'])>=2];Hpos=[r for r in H if r['spread']>0 and scale(r)>0];invalid=[r for r in H if not math.isfinite(scale(r)) or scale(r)<=0];
for r in Hpos:
 l,b,_=choice(r,r['spread']);errors[0]+=l!=r['liked'];errors[1]+=b!=r['best']
print('held multi',len(H),'positive',len(Hpos),'invalid',len(invalid),'old reconstruction mismatches liked/best',errors,'min anchors',min(r['low'] for r in H),min(r['high'] for r in H),flush=True)
for r in Hpos:
 s=scale(r);old=r['spread'];o=r['opts'];r['old_p']=expit(r['gap']/(r['heat']*(1.5-r['skill'])*old));r['new_p']=expit(r['gap']/(r['heat']*(1.5-r['skill'])*s));l,b,d=choice(r,s);r['new_like']=l;r['new_best']=b;r['new_doubt']=d
 # A truly different semantic candidate may win. Common felt noise and margin evidence must remain identical independent list size/order.
 assert s==scale(r)
 before=o[:,3]+r['heat']*(1.5-r['skill'])*s*o[:,4]
 extras=np.array([[200+i,0,-1,min(o[:,3])-max(abs(min(o[:,3])),1e-6)*1e-4*(i+1),float(i)/8] for i in range(8)]); aug=np.concatenate([extras,o[::-1]])
 z=dict(r,opts=aug);ss=scale(z);after=aug[:,3]+z['heat']*(1.5-z['skill'])*ss*aug[:,4];assert ss==s and np.array_equal(before,after[8:][::-1]) and (r['gap']/(s+1e-6)==r['gap']/(ss+1e-6))

def summary(Z,label):
 if not Z:return
 n=len(Z);ratio=np.array([scale(r)/r['spread'] for r in Z]);fixed_ratio=np.array([fixed[r['purpose']]/r['spread'] for r in Z]);p0=np.array([r['old_p'] for r in Z]);p1=np.array([r['new_p'] for r in Z]);d=np.abs(p1-p0);lchg=sum(r['liked']!=r['new_like'] for r in Z);bchg=sum(r['best']!=r['new_best'] for r in Z);top=lambda r:np.max(r['opts'][:,3]);good0=sum(r['opts'][r['liked'],3]==top(r) for r in Z);good1=sum(r['opts'][r['new_like'],3]==top(r) for r in Z);lo=sum(r['opts'][choice(r,scale(r),0)[0],3]==top(r) for r in Z);hi=sum(r['opts'][choice(r,scale(r),1)[0],3]==top(r) for r in Z)
 currents=[r for r in Z if r['cur']>=0];kept0=sum(r['best']==r['cur'] and r['liked']!=r['cur'] for r in currents);kept1=sum(r['new_best']==r['cur'] and r['new_like']!=r['cur'] for r in currents)
 print(label,'n',n,'scale ratios',q(ratio),'mean abs log error contextual vs fixed',round(float(np.mean(abs(np.log(ratio)))),4),round(float(np.mean(abs(np.log(fixed_ratio)))),4),'old/new pair p median',round(float(np.median(p0)),5),round(float(np.median(p1)),5),'pair abs delta',q(d),'liked/decision changed',lchg,bchg,'raw best liked old/new',good0,good1,'weak/strong best liked',lo,hi,'current n/retained despite other preferred old/new',len(currents),kept0,kept1)
 print('   near-deterministic new despite old pair <.95',sum(r['old_p']<.95 and r['new_p']>.9999 for r in Z),'reverse',sum(r['new_p']<.95 and r['old_p']>.9999 for r in Z),'normalized evidence ratio',q(1/ratio))
for purpose,name in P.items():summary([r for r in Hpos if r['purpose']==purpose],name)
for typ in ('sim','real','pressure','incoming'):
 for purpose,name in P.items():summary([r for r in Hpos if r['typ']==typ and r['purpose']==purpose],typ+' '+name)
for g in sorted(set(r['group'] for r in Hpos if r['typ'] in ('pressure','incoming'))):summary([r for r in Hpos if r['group']==g and r['typ'] in ('pressure','incoming')],g)
# previously examined pressure learn cases: descriptive only, not validation.
for g in sorted(set(r['group'] for r in M if r['typ']=='pressure')):
 z=[r for r in M if r['typ']=='pressure' and r['group']==g and r['spread']>0 and scale(r)>0];p0=[expit(r['gap']/(r['heat']*(1.5-r['skill'])*r['spread'])) for r in z];p1=[expit(r['gap']/(r['heat']*(1.5-r['skill'])*scale(r))) for r in z]; print('CONTROL',g,'n',len(z),'med scale previous/new',round(float(np.median([r['spread'] for r in z])),6),round(float(np.median([scale(r) for r in z])),6),'median pair p',round(float(np.median(p0)),5),round(float(np.median(p1)),5))
# Condition on a pass being selected; real target inferred from observed path (not private intention). Same menu, no behaviour fitting.
for train in (True,False):
 Z=[r for r in R if r['typ']=='real' and r['purpose']==4 and r['me']==r['me_label'] and r['train']==train and r['seed']==(((52001+int(r['group'])*1000+int(r['scene']))*1000003+r['me']*7919+1)&0xffffffff)];records=[]
 for r in Z:
  o=r['opts']; ps=(np.isin(o[:,1],[2,3]))&(o[:,2]>=0);target=ps&(o[:,2]==r['to'])
  if not target.any() or r['spread']<=0 or scale(r)<=0:continue
  def loss(sc):
   x=o[:,3]/(r['heat']*(1.5-r['skill'])*sc);return float(logsumexp(x[ps])-logsumexp(x[target]))
  records.append((r['group'],loss(r['spread']),loss(scale(r))))
 print('REAL PASS', 'fit' if train else 'held','real starts',len(Z),'target offered and valid',len(records),'conditional mean NLL old/new',np.mean([r[1:] for r in records],axis=0).round(5))
 for g in sorted(set(r[0] for r in records)):
  u=[r[1:] for r in records if r[0]==g];print('  match',g,'n',len(u),'NLL',np.mean(u,axis=0).round(5))
