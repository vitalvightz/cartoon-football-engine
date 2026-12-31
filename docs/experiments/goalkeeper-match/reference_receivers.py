"""Retrospective real and practice next-receiver geometry, not future knowledge."""
import csv,collections,json
import numpy as np
from practice import real
import measure,summarize
from matches import ROOT
def ray(k,b):
    x,y=b[:2]-[0,34];u,v=k-[0,34]
    return abs(u*y-v*x)/max(.1,np.hypot(x,y))
def inspect(source,items,index):
    out=[];eligible=0
    for match,P,B,has,live,*_ in items:
        for s in (0,1):
            q=index.get((source,match,s),[])
            if not q:continue
            Q,b=real.mine(P,B,s);opp=real.carrier(P,B,has,1-s);g=Q[:,0,0]
            for r in q:
                i=int(r['i']);h=int(opp[i]);end=min(i+9,len(b)-1)
                if end<i+9:continue
                if h<=0 or b[i,2]>1:continue
                eligible+=1
                j=None
                # next distinct controlled outfield receiver while the same side retains last touch
                for z in range(i+1,end):
                    if has[z]!=1-s or not live[z]:break
                    if opp[z]>0 and opp[z]!=h and opp[z+1]==opp[z] and b[z,2]<=1:
                        j=z;break
                if j is None:continue
                d=np.linalg.norm(b[j,:2]-[0,34])
                if d>38:continue  # existing shot horizon
                here=ray(g[i],b[i]);future=ray(g[i],b[j])
                dy0=b[i,1]-34;dy1=b[j,1]-34
                out.append(dict(source=source,match=match,side=s,i=i,dt=(j-i)/5,depth=r['depth'],lateral=r['lateral'],cover=r['cover'],approach=r['approach'],phase=r['phase'],cross_side=int(dy0*dy1<0),future_depth=int(np.digitize(b[j,0],[12,20,35])),future_lateral=int(np.digitize(abs(dy1),[10,20])),current_ray=here,future_ray=future,delta_ray=future-here,kx=float(g[i,0]),next_x=float(b[j,0]),next_y=float(b[j,1]),ball_x=float(b[i,0]),ball_y=float(b[i,1])))
    return eligible,out
if __name__=='__main__':
    D=collections.defaultdict(list)
    for r in csv.DictReader((ROOT/'POSITION_320.csv').open()):
        if r['mode']=='off' and r['depth']=='2':D[r['source'],r['match'],int(r['side'])].append(r)
    measure.COUNT=320
    n,a=inspect('real',measure.reference(),D);m,b=inspect('practice',measure.practice(),D)
    rows=a+b;measure.save('REFERENCE_RECEIVERS.csv',rows)
    fields=[(k,summarize.fn(k)) for k in ('current_ray','future_ray','delta_ray','kx')]
    key=lambda r:(r['lateral'],r['cover'],r['approach'],r['phase'],r['cross_side'],r['future_depth'],r['future_lateral'])
    result=dict(real_eligible=n,practice_eligible=m,real_next=len(a),practice_next=len(b),real_cross=sum(r['cross_side'] for r in a),practice_cross=sum(r['cross_side'] for r in b),matched=summarize.matched(rows,key,fields,boot=500))
    # Post-primary exploratory sensitivity: sparse detailed cells had zero common support.
    # Coarsen by current lateral band and destination depth, exclude cross-side episodes.
    # This is descriptive only, not a claim of conditional validation.
    same_side=[r for r in rows if r['cross_side']==0]
    result['coarse_sensitivity']=summarize.matched(same_side,lambda r:(r['lateral'],int(r['next_x']>=20)),fields,boot=500)
    def clean(x):
        if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
        if isinstance(x,(tuple,list)):return [clean(v) for v in x]
        if isinstance(x,(float,np.floating)) and not np.isfinite(x):return None
        return x
    result=clean(result)
    (ROOT/'REFERENCE_RECEIVERS.json').write_text(json.dumps(result,indent=1,default=float,allow_nan=False));print(result)
