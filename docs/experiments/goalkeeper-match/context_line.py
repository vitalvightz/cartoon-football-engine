"""Match-derived line-depth control, measuring first thought only on existing brain."""
import json, numpy as np
from practice import lab
from matches import ROOT
CASES=[(156,3),(251,2),(590,3)]
def one(r,t,seed,shift):
    j=round(t*5);p=np.r_[r['us'][j],r['them'][j]];p[0]=r['ours'][j];b=np.array(r['ball'][j][:2]);h=r['has'][j]+11
    assert h>11 and r['ball'][j][2]<=1
    four=np.argsort(p[1:11,0])[:4]+1
    p[four,0]+=shift
    # Reject overlap or leaving field: no fabricated contact case.
    d=np.linalg.norm(p[:,None]-p[None],axis=2)+np.eye(22)*999
    if np.min(d)<.8 or (p<0).any() or (p>[105,68]).any():return None
    side=lab.side(level=75,formation='4-3-3',keeping=75)
    run=lab.Run(side,side,seed,lab.start(p.tolist(),tuple(b),h),sees_all=False)
    run.go(.08); F,T,E,_=run.told();q=run.inside(0,0).notes
    thought=next(a for a in T if a.who==0)
    opts=[[int(o.kind),o.x,o.y,o.pace,o.worth,o.gain,o.price,o.effort] for o in q.options[:q.n]]
    return dict(spell=r['spell'],t=t,seed=seed,shift=shift,line=float(p[1:11,0].min()),keeper=p[0].tolist(),ball=b.tolist(),holder=h,perceived=q.holder,place=[thought.place_x,thought.place_y],opts=opts,chosen=q.chosen,future=q.future_holder,weight=q.future_weight,cover=int((p[1:11,0]<b[0]).sum()),min_sep=float(d.min()))
def main():
    data={r['spell']:r for r in json.loads((ROOT/'REPLAYS.json').read_text()) if r['mode']=='off' and r['lo']==20}
    rows=[one(data[case],t,8940100+s,shift) for case,t in CASES for s in range(4) for shift in (-3,0,3)]
    if any(r is None for r in rows):print('invalid',sum(r is None for r in rows))
    (ROOT/'CONTEXT_LINE.json').write_text(json.dumps(rows,separators=(',',':')))
    print('line control',len(rows), 'valid',sum(r is not None for r in rows))
if __name__=='__main__':main()
