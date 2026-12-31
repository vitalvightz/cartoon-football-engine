"""Paired match-block comparisons, not independent releases."""
import json,statistics,collections,numpy as np
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def load(mode):
 rows=[r for p in sorted((ROOT/mode).glob('rows-*.json')) for r in json.loads(p.read_text())];assert len(rows)==320 and [r['seed'] for r in rows]==list(range(8940001,8940321));return rows
def extract(q):
 c=[x for x in q['catches'] if x['release'] is not None];resolved=[x for x in c if x['outcome'] in ('own','opponent')];own=[x for x in c if x['outcome']=='own'];opp=[x for x in c if x['outcome']=='opponent'];early=[x for x in c if x['early_long']];forward=[x for x in c if x['progress10'] is not None];loss_precise=[x for x in opp if x['release']<=105]
 def sum_(field,rows):return sum(x[field] for x in rows)
 return dict(catches=(len(q['catches']),1),releases=(len(c),1),expiry=(sum(x['expiry'] for x in q['catches']),1),own=(len(own),len(resolved)),own_all=(len(own),len(c)),late7=(sum(x['duration']>=7 for x in c),len(c)),all_forward_gone=(sum(x['early_forward']>0 and x['late_forward']==0 for x in c),sum(x['early_forward']>0 for x in c)),opp_all=(len(opp),len(c)),unresolved=(len(c)-len(resolved),len(c)),wait_any=(sum(x['waits']>0 for x in c),len(c)),after2=(sum(x['duration']>2 for x in c),len(c)),duration=(sum_('duration',c),len(c)),distance=(sum_('distance',c),len(c)),aim_progress=(sum_('aim_progress',c),len(c)),own_control_progress=(sum_('control_progress',own),len(own)),progress10=(sum_('progress10',forward),len(forward)),shot10=(sum_('shot10',forward),len(forward)),open_long=(len(early),len(c)),lost_long=(sum_('long_lane_lost',early),len(early)),danger=(sum_('shot_after_loss',loss_precise),len(loss_precise)),loft=(sum(x['kind']==3 for x in c),len(c)),**{f'team_{k}':(v,1) for k,v in q['team'].items()})
if __name__=='__main__':
 a,b=map(load,('base','candidate'));x,y=map(lambda r:[extract(q) for q in r],(a,b));keys=list(x[0]);A=np.array([[q[k] for k in keys] for q in x],float);B=np.array([[q[k] for k in keys] for q in y],float)
 def stat(Z):s=Z.sum(0);return np.divide(s[:,0],s[:,1],out=np.full(len(s),np.nan),where=s[:,1]>0)
 rng=np.random.default_rng(8940001);idx=rng.integers(0,320,(2000,320));d=np.array([stat(B[i])-stat(A[i]) for i in idx]);lo,hi=np.nanpercentile(d,[2.5,97.5],axis=0)
 metrics={k:dict(base=float(p),candidate=float(q),delta=float(q-p),interval=[float(l),float(h)],base_den=float(A[:,j,1].sum()),candidate_den=float(B[:,j,1].sum())) for j,(k,p,q,l,h) in enumerate(zip(keys,stat(A),stat(B),lo,hi))}
 counts={}
 for mode,r in [('base',a),('candidate',b)]:
    c=[v for q in r for v in q['catches']];released=[x for x in c if x['release'] is not None];dur=[v['duration'] for v in released]
    counts[mode]=dict(catches=len(c),outcomes=dict(collections.Counter(x['outcome'] for x in c)),duration_quantiles=np.quantile(dur,[0,.1,.5,.9,1]).tolist(),waited=sum(x['waits']>0 for x in released),early_long=sum(x['early_long']>0 for x in released),lost_long=sum(x['long_lane_lost'] for x in released),shot_after_lost=sum(x['shot_after_loss'] for x in released),expiry=sum(x['expiry'] for x in c),violations=sum(x['duration']>8+1e-5 for x in released))
 print(json.dumps(dict(metrics=metrics,counts=counts),indent=1));(ROOT/'SUMMARY.json').write_text(json.dumps(dict(metrics=metrics,counts=counts),indent=1))
