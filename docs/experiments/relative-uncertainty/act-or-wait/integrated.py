"""Read existing diagnostic outputs only. All pair preferences are model counterfactuals."""
import json,numpy as np,collections as C
from pathlib import Path
from scipy.stats import spearmanr
p=Path(__file__).resolve().parent
def read(f):return list(map(json.loads,f.open()))
ref={r['case']:r for r in read(p.parent/'pair-sensitivity-audit/reference-results.jsonl')}
mr={r['case']:r for r in read(p/'movement.jsonl')}
cheap={r['case']:r for r in read(p.parent/'pair-sensitivity-audit/nonlinear-held-results.jsonl')}
rs=read(p/'opportunity-relative.jsonl')
assert len(rs)==39
def q(x):return np.quantile(x,[.1,.5,.9]).round(7).tolist()
z=[];preds={n:[] for n in (8,16,32)}
for r in rs:
 a=np.array(r['samples']);nom=np.array(r['nominal']);A,B,Ga,Cmin,E,L,Gb,Ea,Eb=a.T
 k=mr[r['case']];t=ref[r['case']]
 assert r['player']==t['player'] and r['time']==t['time'] and not t['old_switch']
 err=max(abs(A-B-np.array(t['total'])))
 now=A-B;dl=Ga-Gb-Ea+Eb;v=now.mean()-np.maximum(dl,0).mean()
 # Very generous absolute waiting upper against immediate A: no turning cost
 # after delay, only original distance term. Also allow cost-free delay.
 upper=A.mean()-np.maximum(B,Ga-Cmin).mean()
 free=A.mean()-np.maximum(B,Ga).mean()
 evpi=np.maximum(now,0).mean()-max(now.mean(),0)
 d0=nom[0]-nom[1];dd=nom[2]-nom[6]-nom[7]+nom[8]
 ec=k['nominal']['a'][8]-k['nominal']['b'][8];ed=nom[7]-nom[8]
 pred=r['delay']*(nom[5]-nom[4])/.7+ed-ec
 approx=now.mean()-np.maximum(now-pred,0).mean()
 for n in preds:
  x=np.array(cheap[r['case']]['samples'][:n]);preds[n].append((v,x.mean()-np.maximum(x-pred,0).mean()))
 z.append([r['case'],now.mean(),dl.mean(),v,evpi,d0-dd,pred,approx,err,ec,ed,upper,free])
z=np.array(z)
print('39 retained cases max original sample margin difference',z[:,8].max(),'now',q(z[:,1]),'delayed',q(z[:,2]),'now minus ideal delayed',q(z[:,3]),'now better',sum(z[:,3]>0),'wait better',sum(z[:,3]<0))
print('perfect immediate info value',q(z[:,4]),'absolutely generous zero-turn waiting bound beaten',sum(z[:,11]>1e-7),'zero effort',sum(z[:,12]>1e-7))
for a,name in [(z[:,5],'nominal'),(z[:,1]-z[:,2],'sample mean')]:
 pr=z[:,6];ratio=np.abs(pr)/np.maximum(np.abs(a),1e-12)
 print(name,'cheap slope+existing effort rank',spearmanr(pr,a).statistic,'same sign',sum(np.sign(pr)==np.sign(a)),'within2same',sum((ratio>=.5)&(ratio<=2)&(np.sign(pr)==np.sign(a))),'MAE',abs(pr-a).mean(),'zero MAE',abs(a).mean())
def policy(name,a,b):
 print(name,'agreement',sum((a>0)==(b>0)),'false act',sum((a<=0)&(b>0)),'false wait',sum((a>0)&(b<=0)),'regret',np.where(b>0,np.maximum(-a,0),np.maximum(a,0)).sum())
policy('full distribution cheap delay',z[:,3],z[:,7])
for n,r in preds.items():
 a,b=np.array(r).T;policy(f'cheap price {n} + cheap delay',a,b)
print('model regret always wait',np.maximum(z[:,3],0).sum(),'always act',np.maximum(-z[:,3],0).sum(),'pred effort increase',sum(z[:,10]>z[:,9]))
for r in sorted(z.tolist(),key=lambda row:row[3])[:4]+sorted(z.tolist(),key=lambda row:row[3])[-4:]:print('model example',r)
rows=read(p/'aligned.jsonl');v=[]
for x in rows:
 a=mr[x['case']];same=abs(a['nominal']['b'][4]-a['recorded'][4])<1e-6
 v.append([x['now'],x['predicted'],x['actual'],x['predicted_effort'],x['actual_effort'],x['own_position_error'],x['own_speed_vector_error'],int(same)])
v=np.array(v)
for label,x in [('aligned all',v),('same gear',v[v[:,7]>0])]:
 print(label,len(x),'sign agreement',sum((x[:,1]>0)==(x[:,2]>0)),'rank',spearmanr(x[:,1],x[:,2]).statistic,'prediction MAE',abs(x[:,1]-x[:,2]).mean(),'unchanged now MAE',abs(x[:,0]-x[:,2]).mean(),'position error',q(x[:,5]),'velocity vector error',q(x[:,6]),'effort MAE',abs(x[:,3]-x[:,4]).mean(),'effort rank',spearmanr(x[:,3],x[:,4]).statistic,'positive now/actual',sum(x[:,0]>0),sum(x[:,2]>0),'lost sign',sum((x[:,0]>0)&(x[:,2]<=0)))
def diff(x,i):return x['a'][i]-x['b'][i]
for k in mr.values():
 if not k['old_switch'] and k.get('next_truth') and k['next_holder']==k['holder'] and k['next_perceived_holder']==k['perceived_holder'] and k['next_perceived_side']==k['perceived_side']:
  a,b=k['truth'],k['next_truth']
  if diff(a,5)>0 and diff(b,5)<=0:print('observed lost sign: case, before net/gain/price/effort, after',k['case'],[round(diff(a,i),7) for i in (5,6,7,8)],[round(diff(b,i),7) for i in (5,6,7,8)])
live=read(p/'live-pairs.jsonl');assert len(live)==39
for label,rows in [('all',live),('cheap act',[x for x in live if x['cheap_act']]),('cheap wait',[x for x in live if not x['cheap_act']])]:
 print('causal historical same-start pairs',label,len(rows))
 for ep in ('endpoint','finish'):
  a=[];base={k:0 for k in ('own','opponent','loose')};early=base.copy()
  for x in rows:
   b,e=x['base'][ep],x['early'][ep];side=x['player']//11
   cls=lambda v:'loose' if v['holder']<0 else 'own' if v['holder']//11==side else 'opponent'
   base[cls(b)]+=1;early[cls(e)]+=1
   a.append([b['target_dist']-e['target_dist'],e['ran']-b['ran'],(e['ball'][0]-b['ball'][0])*(1 if side==0 else -1),e['scene']-b['scene'] if b['scene'] is not None and e['scene'] is not None else np.nan])
  a=np.array(a);print(ep,'holder',base,early,'mean target metres saved, extra metres run, forward ball progress, scene delta',np.nanmean(a,axis=0),'scene pairs',sum(np.isfinite(a[:,3])),'scene delta +/-',sum(a[:,3]>0),sum(a[:,3]<0),'progress +/-',sum(a[:,2]>1e-6),sum(a[:,2]<-1e-6))
 print('events',{i:(sum(x['base']['event_counts'][str(i)] for x in rows),sum(x['early']['event_counts'][str(i)] for x in rows)) for i in (1,2,3,4,7,8,10,11)})
