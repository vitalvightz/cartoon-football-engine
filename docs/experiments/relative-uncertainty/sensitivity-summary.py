from pathlib import Path
import json,numpy as np
from scipy.stats import spearmanr
p=Path(__file__).resolve().parent
rows=list(map(json.loads,(p/'sensitivity-results.jsonl').open()))
meta={r['case']:r for r in map(json.loads,(p/'markers-results.jsonl').open())}
def q(x):return np.quantile(x,[.1,.5,.9]).round(3).tolist()
records=[]
for a in rows:
 z=meta[a['case']];assert a['player']==z['player'] and abs(a['time']-z['time'])<1e-6
 c=np.array(a['contributions']);old=np.array(a['attention']);cur=np.array(z['attention']);sd=np.std(a['samples'],ddof=1);total=c.sum()
 if total<=0 or sd<=0:continue
 order=np.argsort(c)[::-1];old[a['player']%11]=cur[a['player']%11]=-1;ap=np.argsort(old)[::-1];cp=np.argsort(cur)[::-1];deps=[i for i in range(22) if (z['dep']|z['marker'])>>i&1 and i!=a['player']%11];markers=[i for i in range(22) if z['marker']>>i&1]
 records.append([np.sqrt(total),sd,c[order[0]]/total,c[order[:2]].sum()/total,c[ap[0]]/total,c[ap[:2]].sum()/total,float(ap[0]==order[0]),float(order[0] in ap[:2]),c[cp[0]]/total,c[cp[:2]].sum()/total,float(cp[0]==order[0]),float(order[0] in cp[:2]),c[deps].sum()/total,len(deps),float(order[0] in deps),c[markers].sum()/total,len(markers),float(order[0] in markers)])
a=np.array(records);print('pairs',len(a),'local/ensemble SD ratio',q(a[:,0]/a[:,1]),'Spearman',spearmanr(a[:,0],a[:,1]).statistic)
print('oracle top 1 and 2 shares',q(a[:,2]),q(a[:,3]))
print('previous attention top1/2 shares',q(a[:,4]),q(a[:,5]),'hit top contributor',a[:,6:8].mean(axis=0))
print('current attention top1/2 shares',q(a[:,8]),q(a[:,9]),'hit top contributor',a[:,10:12].mean(axis=0))
print('existing dep union holder/race/future/marker share',q(a[:,12]),'cardinality',q(a[:,13]),'contains top contributor',a[:,14].mean())
print('existing markers share',q(a[:,15]),'count',q(a[:,16]),'contains top contributor',a[:,17].mean())
