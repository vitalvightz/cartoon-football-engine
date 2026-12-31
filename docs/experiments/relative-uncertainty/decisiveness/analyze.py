"""Offline pair-confidence and consequence audit; no model fitting or runtime thresholds."""
from pathlib import Path
import json, numpy as np
from scipy.stats import spearmanr
from scipy.special import expit
root=Path(__file__).resolve().parent.parent
here=root/'decisiveness-audit'
def read(path):return list(map(json.loads,path.open()))
def quant(a):return np.quantile(a,[.1,.5,.9]).round(7).tolist()
def rank(a,b):return round(float(spearmanr(a,b).statistic),3)
def metrics(d):
    up=np.maximum(d,0).mean(); down=np.maximum(-d,0).mean()
    p=(np.sum(d>0)+.5*np.sum(d==0))/len(d)
    return p,up,down,up-down,(up-down)/(up+down) if up+down else 0
def regret(t,choice):return np.where(choice,np.maximum(-t,0),np.maximum(t,0))
def summarize(label,rows):
    if not rows:return
    a=np.array(rows); base,t,p,up,down,net,bal,sd,spread,old,pa,pb=a.T
    print(label,'n',len(a),'negative truth',sum(t<0),'median nominal margin',np.median(base),'mean absolute truth',np.mean(abs(t)))
    for n,guess in [('nominal',base>=0),('sample mean',net>=0),('sign-majority',p>=.5)]:
        print(' ',n,'wrong',sum(guess!=(t>=0)),'total regret goals',round(regret(t,guess).sum(),7))
    print('  nominal vs sampled mean MAE',np.mean(abs(base-t)),np.mean(abs(net-t)),
          'sign confidence Brier',np.mean((p-(t>0))**2),'old choice Brier',np.mean((old-(t>0))**2))
    print('  confidence vs nominal margin rank',rank(p,abs(base)),'confidence vs abs expected net rank',rank(p,abs(net)),
          'expected net vs nominal rank',rank(net,base),'total expected downside quantile',quant(down))
    print('  unanimous',sum(p==1),'unanimous abs net p10/50/90',quant(abs(net[p==1])) if any(p==1) else [],
          'uncertain (nonunanimous) abs net p10/50/90',quant(abs(net[(p>0)&(p<1)])) if any((p>0)&(p<1)) else [])
    if label.startswith(('possession','receiving','real')):
        # Option.pace is already calculated probability of physical success for ball choices.
        # Do not interpret it as confidence in a comparison.
        outcome=np.sqrt(pa*(1-pa)+pb*(1-pb))
        print('  ball outcome-risk proxy vs comparative SD rank',rank(outcome,sd),
             'outcome-risk proxy vs absolute comparison error rank',rank(outcome,abs(t-base)),
             'difference completion probability vs relative SD rank',rank(abs(pa-pb),sd))
def key(r):return r['group'],r['case'],r['ordinal'],r['purpose'],r['a'],r['b']
rows=[]
for source in ['shared-results.jsonl','real-results.jsonl']:
    noms={key(r):r for r in read(here/('nominal-'+source))}
    for cap in read(root/'relative-uncertainty-audit'/source):
        for r in cap['rows']:
            n=noms[key({**r,'group':cap['group'],'case':cap['case']})]
            r={**r,'group':cap['group'],'meta':cap['meta'],'nom':n}
            rows.append(r)
def gather(filter_,strict):
    out=[];kept=[]
    for r in rows:
        if not filter_(r):continue
        valid=lambda x:x is not None and (not strict or max(x[2:])<.5)
        vals=[a for a in r['samples'] if valid(a)]
        if len(vals)<16 or not valid(r['actual']):continue
        val=np.array(vals);d=val[:,0]-val[:,1]; base=r['base'][0]-r['base'][1]; truth=r['actual'][0]-r['actual'][1]
        p,up,down,net,bal=metrics(d)
        n=r['nom'];old=expit(base/(max(1e-12,r['spread']*n['heat']*(1.5-n['skill']))))
        out.append([base,truth,p,up,down,net,bal,d.std(ddof=1),r['spread'],old,n['options'][0][4],n['options'][1][4]])
        kept.append((r,d))
    return out,kept
for purpose,label,strict in [(3,'movement',True),(4,'possession',True),(5,'receiving semantic',False)]:
    a,_=gather(lambda r:r['group']=='panel' and r['meta'][0]==74102 and r['purpose']==purpose,strict)
    summarize(label+' held',a)
for purpose,label,strict in [(4,'possession pressure',True),(5,'receiving pressure semantic',False)]:
    a,_=gather(lambda r:r['group']=='control' and r['purpose']==purpose,strict);summarize(label,a)
a,_=gather(lambda r:r['group']=='real',False);summarize('real receiving semantic',a)

# Independent exact ordinary movement challenges, fixed target and gear for all 32 pictures.
ref=read(root/'pair-sensitivity-audit/reference-results.jsonl')
fixed={r['case']:r for r in read(here/'nominal-fixed.jsonl')}
assert len(ref)==len(fixed)==96
out=[];switch=[];components=[]
for r in ref:
    n=fixed[r['case']]; a,b=n['options']
    assert r['player']==n['player'] and r['time']==n['time'] and abs(a[5]-b[5]-r['base'])<1e-7
    d=np.array(r['total']);price=np.array(r['price']);gain=np.array(r['gain']);effort=b[8]-a[8]
    assert max(abs(d-(price+gain+effort)))<1e-7
    p,up,down,net,bal=metrics(d); base=r['base'];t=r['truth'];sd=d.std(ddof=1)
    prior=r['accum']-base/(r['spread']+1e-6)
    old=bool(r['old_switch']); assert old==(r['accum']>=r['sure'])
    oldprob=expit(base/(max(1e-12,r['spread']*r['heat']*(1.5-r['skill']))))
    out.append([base,t,p,up,down,net,bal,sd,r['spread'],oldprob,a[4],b[4]])
    # Retain old prior only to show that these dimensions are not interchangeable.
    choices=[old,prior+base/(sd+1e-6)>=r['sure'],
             prior+max(0,2*p-1)>=r['sure'],prior+max(0,bal)>=r['sure']]
    switch.append([r['case'],t,base,p,net,up,down,prior,r['sure'],*choices])
    components.append([r['case'],sd,price.std(ddof=1),gain.std(ddof=1),abs(a[6]-b[6]),abs(b[7]-a[7]),abs(effort),p,net])
summarize('fixed positive movement',out)
z=np.array(switch);t=z[:,1]
for i,label in enumerate(['original','SD substitution','sign confidence substitution','consequence-balanced confidence substitution']):
    c=z[:,9+i].astype(bool)
    print('frozen',label,'switches',sum(c),'geometry-negative switches',sum(c&(t<0)),'positive holds',sum(~c&(t>0)),
          'geometry regret goals',regret(t,c).sum(),'median switch margin',np.median(z[c,2]))
print('same confidence, different stakes: examples of lowest and highest net for unanimous')
for x in sorted([x for x in switch if x[3]==1],key=lambda x:abs(x[4]))[:2]+sorted([x for x in switch if x[3]==1],key=lambda x:abs(x[4]))[-2:]:
    print(' ',x[:9])
print('nonunanimous large expected improvement')
for x in sorted([x for x in switch if 0<x[3]<1],key=lambda x:abs(x[4]))[-3:]:print(' ',x[:9])
c=np.array(components);dom=c[:,3]>c[:,2]
print('ensemble gain dominates price',sum(dom),'gain SD vs nominal abs gain difference rank',rank(c[:,3],c[:,4]),
      'gain SD vs nominal abs price difference rank',rank(c[:,3],c[:,5]),
      'gain SD vs nominal effort difference rank',rank(c[:,3],c[:,6]))
for label,mask in [('gain-dominant',dom),('price-dominant',~dom)]:
    print(label,'n',sum(mask),'gains abs quantile',quant(c[mask,4]),'price abs quantile',quant(c[mask,5]),
          'gain SD quantile',quant(c[mask,3]),'gain/full SD',quant(c[mask,3]/c[mask,1]))
print('largest gain/full cases',c[np.argsort(c[:,3]/c[:,1])[-6:]].tolist())
