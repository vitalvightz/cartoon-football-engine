from pathlib import Path
import json,numpy as np,collections
p=Path(__file__).resolve().parent
raw=list(map(json.loads,(p/'panel-relative.jsonl').open())); assert len(raw)==96, len(raw)
rows=np.array([r for v in raw for r in v['rows']]); skipped=collections.Counter()
for v in raw:skipped.update(v['skip'])
print('cases',len(raw),'rows',len(rows),'exclusions',skipped)
def rms(x):return np.sqrt(np.mean(x*x))
def report(x,ref):
 e=x[:,11]; s=x[:,13]; v=x[:,10];d=x[:,9]; un=x[:,14]
 print('n',len(x),'abs-error mean',np.mean(abs(e)),'RMS',rms(e),'median abs error',np.median(abs(e)),'pair reverse',np.mean(v<0),'median old spread',np.median(s),'RMS / fitted',rms(e)/ref,'corr abs residual/median',np.corrcoef(abs(e),s)[0,1],'corr abs residual/uncertainty',np.corrcoef(abs(e),un)[0,1])
 print('  fraction abs err within fitted RMS',np.mean(abs(e)<=ref),'within 1.96 RMS',np.mean(abs(e)<=1.96*ref),'within old median',np.mean(abs(e)<=s),'raw gap median',np.median(d),'median evidence ratio new/old',np.median((s+1e-6)/(ref+1e-6)))
for kind in (3,4,5):
 fit=rows[(rows[:,1]==74101)&(rows[:,2]==kind)]
 held=rows[(rows[:,1]==74102)&(rows[:,2]==kind)]
 ref=rms(fit[:,11])
 print('purpose',kind,'fit RMS',ref,'fit')
 report(fit,ref); print('held');report(held,ref)
 for pressure in (0,1):
  for deep in (0,1):
   print('held pressure,deep',pressure,deep);report(held[(held[:,3]==pressure)&(held[:,4]==deep)],ref)
