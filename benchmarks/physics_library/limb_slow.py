"""A clipped arm and a clipped leg in slow motion: the engine, the prototype, the reference   -> results/limb_slow_arm.png .gif, limb_slow_leg.png .gif

    py -3.12 benchmarks/physics_library/limb_slow.py engine      the engine's own scene, from the repository root   -> results/limb_slow.json
    REFERENCE_PYTHON benchmarks/physics_library/limb_slow.py     the other two, and the drawings

The arm: someone who stands and does not look is run past at 10.8 km/h, 45 cm to the side. The engine's own bodies meet with everything they have (arms, trunk, thighs) and both give way; the other
two have only the runner's trunk, as a ball of the runner's weight that goes straight on, and a shoulder that stays. So its rows show how an arm behaves and not one and the same blow. The leg: a runner's shin clipped from the side by a
4 kg ball (about another leg) at 18 km/h; there is no such scene in the engine, so its row is the engine's rule, imitated."""
import json,sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent; FILE=HERE/'results'/'limb_slow.json'; SPEED,ASIDE=3.,.45


def engine():
    from engine_side import body,held_to,parts,run,sc
    a=held_to(sc.body(sc.ath(),18.8,34+ASIDE,SPEED,0.,(27.,34+ASIDE),0.),SPEED)
    with sc.heedless(a=3,b=3): rows=run(dict(a=a,b=body()),1.)
    out=[]
    for t,players,_ in rows:
        z,by=parts(players['b'],t),parts(players['a'],t); upper,fore=z['left_arm']; end=lambda p,s: (np.array(p.centre)+s*np.array(p.axis)).tolist()
        out.append(dict(arm=[end(upper,1),end(upper,-1),end(fore,-1)],hand=z['left_hand'][0].centre,trunk=[by['torso'][0].centre,by['torso'][0].radius],radii=[upper.radius,fore.radius],runner=[[end(p,1),end(p,-1),p.radius] for n in ('torso','chest','right_arm','right_hand','right_thigh') for p in by[n]]))
    FILE.write_text(json.dumps(json.loads(json.dumps(out,default=list),parse_float=lambda v: round(float(v),4))))


def posed(L,joints,hand):
    """limb_spring.py's arm, laid along the engine's own joints."""
    l=L.limb('arm','hanging',(1.8,76.),'relaxed'); at=np.array(joints); w=[(b-a)/np.linalg.norm(b-a) for a,b in zip(at,at[1:])]; ends=l['root'],l['middle'],l['end']
    for n,b in enumerate(l['bones']): b[1]=at[n]+float((b[1]-ends[n])@b[4])*w[n]; b[4]=w[n]
    h=np.cross(*w); l.update(root=at[0],middle=at[1],end=at[2],hinge=h/np.linalg.norm(h)); return l


def drawn(name,title,rows,start,first,last,view,limits):
    """rows: (label, [three points of the limb at each tick], [what strikes: (point, point, radius) at each tick], [the limb as posed])."""
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.animation import FuncAnimation,PillowWriter
    from matplotlib.patches import Circle
    ink,soft,blue='#1f1f1e','#6b6a66','#2a78d6'; i,j=view
    def one(ax,row,n):
        _,limb,by,pose,radii=row
        for p,q,r in by[n]:
            for s in np.linspace(0,1,13): ax.add_patch(Circle(((1-s)*p[i]+s*q[i],(1-s)*p[j]+s*q[j]),r,color='#d9d7d0',lw=0,zorder=1))
        k=np.array(pose[n]); ax.plot(k[:,i],k[:,j],color='#a3a19a',lw=1.2,ls=(0,(3,2)),zorder=3); k=np.array(limb[n])
        for a,b,r in zip(k,k[1:],radii):
            for s in np.linspace(0,1,25): ax.add_patch(Circle(((1-s)*a[i]+s*b[i],(1-s)*a[j]+s*b[j]),r,color=blue,lw=0,zorder=2))
        ax.plot(k[:,i],k[:,j],'-o',color=ink,lw=1.2,ms=3,zorder=4); ax.set_xlim(*limits[0]); ax.set_ylim(*limits[1]); ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([]); ax.spines[:].set_color('#e4e3df')
    ticks=np.linspace(first,last,8).round().astype(int); high=(limits[1][1]-limits[1][0])/(limits[0][1]-limits[0][0]); fig,axes=plt.subplots(len(rows),8,figsize=(13,13/8*high*len(rows)+.7),squeeze=False)
    for row,line in zip(rows,axes):
        for n,ax in zip(ticks,line): one(ax,row,n)
        line[0].set_ylabel(row[0],color=ink,fontsize=9.5)
    for n,ax in zip(ticks,axes[0]): ax.set_title(f'{(n-start)*1000/240:.0f} ms',color=soft,fontsize=9.5)
    fig.suptitle(title,x=.01,ha='left',color=ink,fontsize=11); fig.tight_layout(rect=(0,0,1,.98)); fig.savefig(HERE/'results'/f'{name}.png',dpi=100); plt.close(fig)
    fig,axes=plt.subplots(1,len(rows),figsize=(3*len(rows),3*high+.8))
    def frame(n):
        for row,ax in zip(rows,axes): ax.clear(); one(ax,row,n); ax.set_title(row[0],color=ink,fontsize=9.5)
        fig.suptitle(f'{(n-start)*1000/240:.0f} ms, a tenth of real speed',color=soft,fontsize=9)
    frame(first); fig.tight_layout(rect=(0,0,1,.96)); FuncAnimation(fig,frame,range(first,last+1)).save(HERE/'results'/f'{name}.gif',writer=PillowWriter(fps=24),dpi=70); plt.close(fig)


def main():
    import limb_contact as C,limb_spring as L
    library,_=L.build();
    # The arm
    seen=json.loads(FILE.read_text()); radii=seen[0]['radii']; far=lambda s: np.linalg.norm(np.array(s['arm'][2])-s['arm'][0]-(np.array(seen[0]['arm'][2])-seen[0]['arm'][0])); print('the engine moves the wrist',round(100*max(map(far,seen)),1),'cm')
    # as long before it as the ball is still clear
    l=posed(L,seen[0]['arm'],seen[0]['hand']); C.ending(l,'arm',(0,0,np.degrees(np.arccos(np.clip(l['bones'][0][4]@l['bones'][1][4],-1,1)))))
    wrist=seen[0]['arm'][2]; near=lambda s: min(s['runner'][:2],key=lambda c: min(abs(c[0][1]-wrist[1]),abs(c[1][1]-wrist[1]))); end=lambda c: min(c[:2],key=lambda e: abs(e[1]-wrist[1])); trunk=lambda s: end(near(s)); r=near(seen[0])[2]; begin=next(n for n,s in enumerate(seen) if C.overlap(l,(trunk(s),0,0,r),radii)>-.04)
    by=(trunk(seen[begin]),(SPEED,0.,0.),76.,r); law=C.flesh(grip=.45); a=C.ours(library,l,by,law=law,radii=radii); b=C.theirs(l,by,law=law,radii=radii); print('prototype',round(100*L.size(a['off']).max(),1),'reference',round(100*L.size(b['off']).max(),1),C.held(a,b))
    gone=lambda x: np.array(by[0])+np.cumsum(np.array(by[1])-x['lost']/by[2],axis=0)/240; ball=lambda x: [[(p,p,r)] for p in gone(x)]; still=[seen[0]['arm']]*C.TICKS
    shift=lambda s,points: np.array(points)-s['arm'][0]+seen[0]['arm'][0]; real=seen[begin:begin+C.TICKS]
    x,y,z=seen[0]['arm'][0]; drawn('limb_slow_arm','An arm clipped by a runner at 10.8 km/h, seen from the side (the runner passes from left to right)',[('The engine now',[shift(s,s['arm']) for s in real],[[(*shift(s,(p,q)),k) for p,q,k in s['runner']] for s in real],[s for s in still[:len(real)]],radii),('Prototype',a['at'],ball(a),still,radii),('MuJoCo',b['at'],ball(b),still,radii)],0,0,min(len(real),C.TICKS)-1,(0,2),((x-.55,x+.6),(z-.72,z+.12)))
    # The leg
    phase,hertz,kind=.1,1.4,'leg'; make=lambda p: C.ending(L.limb(kind,p,(1.8,76.),'relaxed'),kind,p); poses=C.swung(phase,None,2,C.TICKS,make,kind,hertz); l=poses[2]; radii=tuple(C.B['radii'][k] for k in ('thigh','shin'))
    by,_=C.meeting(poses[2],(1,.7),(0.,1.,0.),'bump',5.,radii); by=(by[0],by[1],4.,by[3]); law=C.flesh(grip=.45); more=dict(law=law,radii=radii); a=C.ours(library,poses,by,**more); t=C.ours(library,poses,by,law=C.HARD,radii=radii,today=True); b=C.theirs(l,by,phase=phase,kind=kind,hertz=hertz,**more); print('leg: the foot is at most',*(round(100*max(np.linalg.norm(p[2]-q[2]) for p,q in zip(x['at'],b['at'])),1) for x in (a,t)),'cm from where the reference has it: prototype, engine rule')
    gone=lambda x: np.array(by[0])+np.cumsum(np.array(by[1])-x['lost']/by[2],axis=0)/240; ball=lambda x: [[(p,p,by[3])] for p in gone(x)]; still=[(p['root'],p['middle'],p['end']) for p in poses[2:]]; x,y,z=l['root']
    drawn('limb_slow_leg',"A running leg clipped from the side at 18 km/h, seen from the front",[("The engine's rule,\nimitated",t['at'],ball(t),still,radii),('Prototype',a['at'],ball(a),still,radii),('MuJoCo',b['at'],ball(b),still,radii)],0,0,C.TICKS-1,(1,2),((y-.5,y+.6),(z-1.0,z+.12)))


if __name__=='__main__': engine() if sys.argv[1:]==['engine'] else main()
