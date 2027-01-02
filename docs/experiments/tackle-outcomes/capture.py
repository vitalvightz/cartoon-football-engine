"""Export selected full live passages through the existing Run/inside interface."""
import json, pathlib, sys, numpy as np
from practice import lab,replay
from validate import live_run
def opt(q): return [int(q.kind),int(q.who),float(q.x),float(q.y),float(q.pace),float(q.worth),float(q.gain),float(q.price),float(q.effort)]
def capture(c,q):
    r,k=live_run(c,q,True,12); f,t,e,_=r.told()
    # Need a short record of every realised thought, and real option menu
    # for the selected defender's first successive thoughts.
    th=[dict(t=float(x.t),who=int(x.who),holder=int(x.holder),chose=opt(x.chose),nearly=opt(x.nearly),place=[float(x.place_x),float(x.place_y)]) for x in t]
    et=[dict(t=float(x.t),what=int(x.what),who=int(x.who),to=int(x.to),kind=int(x.kind)) for x in e]
    frames=[dict(t=float(x.t),xy=[[float(x.x[i]),float(x.y[i])]for i in range(22)],ball=[float(x.bx),float(x.by)],holder=int(x.holder)) for x in f]
    menus=[]
    for x in [z for z in th if z['who']==k][:80]:
        ins=r.inside(k,max(0,x['t']-.0001))
        if ins is None:continue
        n=ins.notes
        menus.append(dict(t=float(ins.t),holder=int(n.holder),options=[opt(n.options[i])for i in range(n.n)],chosen=int(n.chosen),doubt=float(n.doubt),sure=float(n.sure),kept=bool(n.kept),ball=[float(n.ball_x),float(n.ball_y)],ball_age=float(n.ball_age),forecast_holders=list(n.next_holder),forecast_xy=[[float(n.next_x[h*22+i]),float(n.next_y[h*22+i])]for h in range(2)for i in range(22)]))
    us,them,b,*_=q
    cut=c['cut']; pro=[dict(t=i/5,xy=np.concatenate([us[cut+i],them[cut+i]]).tolist(),ball=b[cut+i,:2].tolist()) for i in range(min(61,len(b)-cut))]
    return dict(c=c,k=k,frames=frames,thoughts=th,events=et,menus=menus,professional=pro)
if __name__=='__main__':
    folder,cases,out,*ids=sys.argv[1:]
    qs=replay.attacks(folder,most=18); cs=json.load(open(cases))
    result=[capture(cs[int(i)],qs[cs[int(i)]['i']]) for i in ids]
    pathlib.Path(out).write_text(json.dumps(result))
