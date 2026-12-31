"""Controlled CDM evidence; original practice runtime and disposable diagnostic copy."""
import ctypes as C, itertools, json, pathlib, shutil, sys, tempfile
import numpy as np
from practice import lab
HERE=pathlib.Path(__file__).resolve().parent
DIAG='diag' in sys.argv
def setup(case,g,v,mirror):
    form='4-1-4-1' if case=='A' or g==0 else '4-2-3-1'
    if case=='A':
        # The pivot, forward central midfielder 7, recycling CB 2.
        p=np.array([(7,34),(24,56),(18,41),(18,27),(24,12),(34,34),(49,57),(49,37),(48,24),(49,10),(64,34),
                    (100,34),(81,11),(78,27),(78,41),(81,57),(56,47),(57,20),(59,55),(62,33),(59,10),(46,17)],float)
        if g:p[:11,0]+=15;p[11:,0]=np.minimum(100,p[11:,0]+12)
        if v in (1,5):p[19]=(p[5]+p[7])*.5
        if v==2:p[19]=p[7]+(1,1)
        if v in (3,5,7):p[21]=p[5]+(2,0)
        if v==4:p[2]+=(16,0);p[3]+=(15,0)
        if v in (6,7):p[2,1]=62;p[3,1]=6
        holder=5
    else:
        # Carrier 16, central outlet 19, other striker 21. Partner 6 available or not.
        p=np.array([(5,34),(26,54),(23,41),(23,27),(26,14),(35,36),(39,53),(44,42),(43,24),(38,12),(58,33),
                    (100,34),(71,12),(70,26),(70,42),(71,56),(44,44),(65,22),(55,55),(30,34),(54,11),(26,47)],float)
        if g:p[5]=(35,41);p[6]=(35,24);p[7]=(53,55);p[8]=(54,34);p[9]=(53,12)
        if v==0:p[19]=(57,9)  # remote vs central
        if v in (2,4):p[6]=p[19]+(0,-2.0) # teammate protects central outlet
        if v in (3,4):p[7]=p[16]+(-1.5,0) # carrier already delayed in both
        holder=16
    own=[0,4,3,2,1,5,9,8,7,6,10] if form=='4-1-4-1' else [0,4,3,2,1,6,5,9,8,7,10]
    opp=[11+i for i in [0,4,3,2,1,6,5,9,8,7,10]]
    order=np.array(own+opp) if mirror else np.arange(22)
    # Opp carrier is a DM slot; mirror changes ID but same intended geometry.
    if mirror:p=p[order].copy();p[:,1]=68-p[:,1]
    return p, int(order[holder]),int(order[5]),order,form

def getrow(case,g,v,mirror,seed):
    p,h,obs,order,form=setup(case,g,v,mirror)
    a=lab.side(level=75,formation=form,keeping=75);b=lab.side(level=75,formation='4-2-3-1',keeping=75)
    ball=p[h].copy();ball[0]+=.45 if h<11 else -.45
    r=lab.Run(a,b,seed,lab.start(p.tolist(),tuple(ball),h),sees_all=False);r.go(1.8)
    info=r.inside(obs,0)
    if not info or info.notes.holder!=h:return dict(case=case,g=g,v=v,mirror=mirror,seed=seed,valid=False)
    n=info.notes; y=lambda v:68-v if mirror else v
    who=lambda k:int(order[k]) if k>=0 else -1
    row=dict(case=case,g=g,v=v,mirror=mirror,seed=seed,valid=True,t=info.t,holder=who(n.holder),chosen=n.chosen,
        ball=[n.ball_x,y(n.ball_y)],saw=[[n.x[j],y(n.y[j])] for j in order],
        age=[n.age[j] for j in order],sight=[int(n.sight[j]) for j in order],unsure=[n.unsure[j] for j in order],
        risk=[n.risk[j-11] for j in order[11:]],press=[n.press[j] for j in order[:11]],
        opts=[[int(o.kind),who(o.who),o.x,y(o.y),o.pace,o.worth,o.gain,o.price,o.effort,n.felt[i]] for i,o in enumerate(n.options[:n.n])])
    if DIAG:
        z=list((C.c_float*2048).in_dll(lab.lib(),'cdm_data'))
        assert int(z[0])==n.n and abs(z[1]-info.t)<1e-5,(case,g,v,mirror,seed,z[:2],n.n,info.t)
        summary=z[:32];opt=[z[32+i*24:32+(i+1)*24] for i in range(n.n)]
        if case=='B':
            # Hook uses actual opponent slot 8/10 (mirror invariant), canonicalise candidate y.
            for q in opt:
                if q[0]:q[2]=y(q[2])
            summary[3]=y(summary[3])
        row['diag']=dict(summary=summary,options=opt)
    F,T,E,_=r.told()
    row['frames']=[[f.t,f.x[obs],y(f.y[obs]),f.bx,y(f.by),who(f.holder)] for f in F]
    row['events']=[[e.t,lab.EVENTS[e.what],who(e.who),who(e.to)] for e in E]
    return row

def diagnostic():
    temp=pathlib.Path(tempfile.mkdtemp())/'practice'
    for src in lab.HERE.glob('**/*.[ch]pp'):
        dst=temp/src.relative_to(lab.HERE);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
    p=temp/'mind/think.cpp';s=p.read_text();m='static void without_it(Mind&'
    s=s.replace(m,'extern "C" { float cdm_data[2048]; }\n'+m,1)
    m='    if (explains && attacking && best.kind == Kind::go)'
    assert s.count(m)==1;s=s.replace(m,(HERE/'observe_b.inc').read_text()+'\n'+m)
    m='    m.doing = best;\n    if (notes) {\n        note(*notes, 0, .15f'
    assert s.count(m)==1;s=s.replace(m,(HERE/'observe_a.inc').read_text()+'\n'+m);p.write_text(s)
    lab.HERE=temp;lab.lib()

if __name__=='__main__':
    if DIAG:diagnostic()
    rows=[]
    if 'follow' in sys.argv:
        for g,v,m,seed in itertools.product(range(2),(6,7),(False,True),range(89101,89105)):
            rows.append(getrow('A',g,v,m,seed))
        print(json.dumps(rows,separators=(',',':')));sys.exit()
    for case,nvar in [('A',6),('B',5)]:
        for g,v,m,seed in itertools.product(range(2),range(nvar),(False,True),range(89101,89105)):
            rows.append(getrow(case,g,v,m,seed))
    print(json.dumps(rows,separators=(',',':')))
