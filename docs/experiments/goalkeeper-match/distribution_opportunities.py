"""Same release proxy, add existing ground-lane geometry at last keeper sample."""
import csv,collections,json,numpy as np
from practice import real
import measure,summarize
from matches import ROOT
def one(source,items,lookup):
    out=[]
    for match,P,B,has,live,*_ in items:
        for s in (0,1):
            rows=lookup.get((source,match,s),[])
            if not rows:continue
            Q,b=real.mine(P,B,s);us=Q[:,0];them=Q[:,1]
            for r in rows:
                i=int(r['release'])-1
                if i<0 or not np.isfinite(b[i,:2]).all() or not np.isfinite(us[i,0]).all():continue
                here=b[i,:2];mates=us[i,1:][np.isfinite(us[i,1:]).all(1)];other=them[i][np.isfinite(them[i]).all(1)]
                if len(mates)!=10 or len(other)!=11:continue
                dist=np.linalg.norm(mates-here,axis=1)
                lane=real.open_way(here[None],mates[None],other[None])[0][0]
                opponent=np.min(np.linalg.norm(mates[:,None]-other[None],axis=2),axis=1)
                # 30m is UEFA descriptive long-pass grouping, not an engine rule.
                long=dist>=30;short=(dist>3)&(dist<30);forward=mates[:,0]>here[0]
                out.append(dict(**r,long_mates=int(long.sum()),long_ground_lanes=int((long&lane).sum()),forward_long_ground=int((long&lane&forward).sum()),short_ground_lanes=int((short&lane).sum()),longest_ground=float(max(dist[lane],default=0)),deepest_teammate=float(mates[:,0].max()),nearest_long_opponent=float(min(opponent[long],default=99))))
    return out
if __name__=='__main__':
    rows=list(csv.DictReader((ROOT/'DISTRIBUTION_320.csv').open()));g=collections.defaultdict(list)
    for r in rows:
        if r['outcome'] in ('own','opponent'):g[r['source'],r['match'],int(r['side'])].append(r)
    measure.COUNT=320
    data=one('real',measure.reference(),g)+one('practice',measure.practice(),g)
    measure.save('DISTRIBUTION_OPPORTUNITIES.csv',data)
    key=lambda r:(int(np.digitize(float(r['ballx']),[5,12,18])),int(np.digitize(float(r['pressure']),[4,8,15])))
    fields=[(k,summarize.fn(k)) for k in ('travel','dx','long_mates','long_ground_lanes','forward_long_ground','short_ground_lanes','longest_ground','deepest_teammate')]
    a=summarize.matched(data,key,fields,boot=500)
    b=summarize.matched(data,lambda r:(*key(r),int(int(r['long_ground_lanes'])>0)),fields,boot=500)
    # Exploratory sensitivity after the primary comparison, not causal matching.
    c=summarize.matched(data,lambda r:(*key(r),int(np.digitize(int(r['long_mates']),[3,6]))),fields,boot=500)
    d=summarize.matched(data,lambda r:(*key(r),int(np.digitize(float(r['deepest_teammate']),[40,55,70]))),fields,boot=500)
    result=dict(base=a,with_long_lane=b,with_distant_teammates=c,with_deepest_teammate=d)
    (ROOT/'DISTRIBUTION_OPPORTUNITIES.json').write_text(json.dumps(result,indent=1,default=float));print(result)
