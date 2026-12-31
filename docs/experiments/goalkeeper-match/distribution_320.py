from matches import ROOT,FIRST
import measure,summarize,csv,json
import numpy as np
if __name__=='__main__':
    measure.FIRST=FIRST+64;measure.COUNT=256
    _,extra,_,events=measure.inspect_set('practice',measure.practice())
    d=list(csv.DictReader((ROOT/'DISTRIBUTION.csv').open()))+extra
    e=list(csv.DictReader((ROOT/'EVENTS.csv').open()))+events
    measure.save('DISTRIBUTION_320.csv',d);measure.save('EVENTS_320.csv',e)
    a=summarize.matched(d,lambda r:(int(np.digitize(float(r['ballx']),[5,12,18])),int(np.digitize(float(r['pressure']),[4,8,15]))), [('own',lambda r:float(r['outcome']=='own')),('dx',summarize.fn('dx')),('travel',summarize.fn('travel'))],eligible=lambda r:r['outcome'] in ('own','opponent'),boot=500)
    (ROOT/'DISTRIBUTION_320.json').write_text(json.dumps(a,indent=1,default=float));print(a)
