"""No body goes deeper into another than flesh gives (Solid)."""
import math
from ball import POST_RADIUS, along_bone, thick
from body import STUD_TIP
from dataclasses import replace
from types import SimpleNamespace
from utils import clamp
from .constants import BENDS, FLESH, GIVE_BACK, GIVE_MOST, GIVE_SPEED, CONTACT_STIFFNESS, HIP_HOLDS, LIMB_MASS, LIMB_STIFFNESS
from .falling import _in_frame, on_bone, slide_turn
from .zones import bending, body_zones

TRUNK=('torso','chest','neck','head')
FIRM=('torso','chest','left_thigh','right_thigh')     # what push_apart takes as firm
LIMBS=[(side,limb) for limb in ('arm','leg') for side in ('left','right')]
# How often the contacts of a tick are gone over, and how near (m, or m/s) is near enough.
ROUNDS,NEAR=24,1e-3


def flesh(zone):
    """How far a part gives under a hard press, m."""
    return FLESH[zone.zone.rpartition('_')[2]]


def nearest(a,b,reach):
    """[(where on a, where on b, line from b to a, distance)] of two parts
    less than ``reach`` from touching: where they are nearest, and the ends
    of either, for two that lie along each other."""
    ax,bx=a.axis,b.axis; (x,y,z),(u,v,w)=a.centre,b.centre
    d=(x-u,y-v,z-w); far=a.radius+b.radius+abs(a.taper)+abs(b.taper)+reach
    span=far+(math.hypot(*ax) if ax else 0.)+(math.hypot(*bx) if bx else 0.)
    if d[0]*d[0]+d[1]*d[1]+d[2]*d[2]>=span*span: return ()
    if ax is None or bx is None:
        where=((0. if ax is None else along_bone(b.centre,a.centre,ax,a.taper),0. if bx is None else along_bone(a.centre,b.centre,bx,b.taper)),)
    else:
        aa,bb,ab=(sum(p*q for p,q in zip(*v)) for v in ((ax,ax),(bx,bx),(ax,bx)))
        da,db=(sum(p*q for p,q in zip(d,v)) for v in (ax,bx)); square=aa*bb-ab*ab
        s=clamp((ab*db-bb*da)/square,-1.,1.) if square>1e-9*aa*bb else 0.
        for _ in range(2): t=clamp((ab*s+db)/bb,-1.,1.); s=clamp((ab*t-da)/aa,-1.,1.)
        where=[(s,t)]
        if ab*ab>.75*aa*bb: where+=[(e,clamp((ab*e+db)/bb,-1.,1.)) for e in (1.,-1.)]+[(clamp((ab*e-da)/aa,-1.,1.),e) for e in (1.,-1.)]
    out=[]
    for s,t in where:
        line=tuple(d[k]+(s*ax[k] if ax else 0.)-(t*bx[k] if bx else 0.) for k in range(3)); apart=math.hypot(*line)
        if 0<apart<thick(a,s)+thick(b,t)+reach: out.append((s,t,line,apart))
    return out


def one_limb(m,n,upper):
    """Whether two parts of one body are joined, or always lie together (``upper``: the first is an upper arm)."""
    if m in TRUNK and n in TRUNK: return True
    (s,_,p),(t,_,q)=m.partition('_'),n.partition('_')
    return bool(p and q) and (s==t or p==q=='thigh') or 'thigh' in (p,q) and (m in TRUNK or n in TRUNK) or upper and n in TRUNK


def off_feet(player,time):
    """Whether it is in the air, and up as its gait has it."""
    gait=player.gait
    return player.dive is None and gait is not None and gait.rise is not None and (player.airborne(time) or None not in (gait.left.lift,gait.right.lift))


class Moves:
    """The ways one body can give this tick, and how far it has: hips across
    the turf (x, y), up, turned; chest bent back (x, y); each hand and foot.

    ``gone`` is how far it has been moved already this tick and ``most`` how
    far (m) that may be: what came together in a tick is undone, no more."""

    def __init__(self, key, player, zones, time, held, gone, most):
        self.key,self.player,self.gone,self.most=key,player,gone,most
        uppers=[next(z for z in zones if z.zone==side+part) for side in ('left','right') for part in ('_arm','_thigh')]
        self.uppers={id(z) for z in uppers}; self.hips={z.zone.partition('_')[0]: on_bone(z,1.) for z in uppers if z.zone.endswith('_thigh')}
        jumps=player.airborne(time)
        m=player.mass; self.by=[1/m,1/m,0.,1/(m*player.turn_inertia),1/(BENDS[1]*m),1/(BENDS[1]*m)]+[0.]*12
        self.by_hips=(1/m,1/m,1/m,self.by[3])
        gait,down=player.gait,player.dive; fallen=self.fallen=down is not None and down.fall
        self.flies=off_feet(player,time)
        self.stands={side for side in ('left','right') if down is None and gait is not None and getattr(gait,side).lift is None and not jumps}
        self.strides=down is None and not jumps
        if fallen or self.flies: self.by[2]=1/m
        self.free={}        # limb: (its first move, how far its end may still go)
        for n,(side,limb) in enumerate(LIMBS):
            if (side,limb) in held or limb=='leg' and (side in self.stands or down is not None and not fallen): continue
            self.free[side,limb]=6+3*n
            # An arm that presses on somebody has its chest behind it; a loose one goes round it.
            hand=player.hands[side=='right'] if limb=='arm' else None
            for k in range(3): self.by[6+3*n+k]=1/((BENDS[1] if hand and hand.held else LIMB_MASS[limb])*m)
            if limb=='leg' and self.strides: self.by[6+3*n+2]=0.      # a stride's foot is moved along the turf
        self.bends_left=max(0.,BENDS[0]-math.hypot(*player.bent or (0.,0.)))
        self.go=[0.]*18

    def rows(self, zone, s, point, normal, sign):
        """[(move, how much of it goes into closing the gap)] at ``point``."""
        name=zone.zone; side,_,part=name.partition('_'); n=tuple(sign*v for v in normal)
        first=self.free.get((side,'arm' if part in ('arm','hand') else 'leg' if part else None))
        if first is not None:
            # A limb turns about its root: next to it, it cannot go round.
            along=1. if part in ('hand','foot') else .25-.25*s if id(zone) in self.uppers else .75-.25*s
            if along>=.35: return [(first+k,along*n[k]) for k in range(3) if self.by[first+k]]
        share=1.
        if side in self.stands and part in ('foot','shin','thigh'): share=clamp(point[2]/(.53*self.player.height),0.,1.)     # its boot stays where it is
        x,y=point[0]-self.player.middle[0],point[1]-self.player.middle[1]
        out=[(k,share*j) for k,j in ((0,n[0]),(1,n[1]),(2,n[2]),(3,x*n[1]-y*n[0])) if self.by[k] and share>.15 and j]
        bends=bending(name)
        if bends and not self.fallen: out+=[(4,bends*n[0]),(5,bends*n[1])]
        return out

    def limit(self):
        """Hold every move within what joints allow; what is held gives no more."""
        go,by=self.go,self.by; used=self.player.bent or (0.,0.)
        now=[a+b for a,b in zip(self.gone,go)]; size=math.hypot(*now)
        if size>self.most:
            go[:2]=(v*self.most/size-w for v,w in zip(now,self.gone)); by[0]=by[1]=0.
        size=math.hypot(go[4]+used[0],go[5]+used[1])
        if size>BENDS[0]:
            go[4],go[5]=((go[4+k]+used[k])*BENDS[0]/size-used[k] for k in (0,1)); by[4]=by[5]=0.
        turned=self.gone[2]+go[3]; most=2*self.most/self.player.height       # its head and feet no further either
        if abs(turned)>most: go[3]=math.copysign(most,turned)-self.gone[2]; by[3]=0.
        if self.fallen and go[2]<-self.player.dive.over: go[2]=-self.player.dive.over; by[2]=0.

    def moved(self, time):
        """The player where the moves so far have it."""
        player,go=self.player,self.go; gait=player.gait
        down=self.fallen; aside=list(player.aside)
        def local(v):
            return _in_frame(player.facing,player.dive.rotate(v,time,True) if down else slide_turn(player.dive,v,time,True) if player.dive is not None else v)
        for n,name in enumerate(LIMBS):
            v=go[6+3*n:9+3*n]
            if name not in self.free or not any(v): continue
            if name[1]=='leg' and self.strides:
                share=min(1.,GIVE_MOST*player.height/math.hypot(*v)); v=[share*a for a in v]     # no further than any other limb
                foot=getattr(gait,name[0]); gait=replace(gait,**{name[0]:replace(foot,astray=tuple(a+b for a,b in zip(foot.astray,v)))}); continue
            v=[a+b for a,b in zip(aside[n] or (0.,)*3,local(v))]; most=GIVE_MOST*player.height/(math.hypot(*v) or 1.)
            aside[n]=tuple(min(1.,most)*a for a in v)
        bent=player.bent
        if go[4] or go[5]: bent=tuple(a+b for a,b in zip(bent or (0.,0.),go[4:6]))
        dive=player.dive
        if go[2]:
            if down: dive=replace(dive,over=max(0.,dive.over+go[2]),over_rate=max(dive.over_rate,0.) if go[2]>0 else dive.over_rate)
            elif self.flies: gait=replace(gait,rise=(gait.rise[0]+go[2],*gait.rise[1:]))
        if go[3] and dive is not None:
            c,s=math.cos(go[3]),math.sin(go[3]); dx,dy=dive.direction; dive=replace(dive,direction=(c*dx-s*dy,s*dx+c*dy))
        # It turns about its middle, not its hips.
        x,y,*v=player.state; mx,my=player.middle; x,y=x+go[0]-go[3]*(y-my),y+go[1]+go[3]*(x-mx)
        return replace(player,state=(x,y,*v),facing=math.remainder(player.facing+go[3],math.tau) if go[3] else player.facing,
                       aside=tuple(aside),bent=bent,gait=gait,dive=dive)


def post(centre, axis):
    return SimpleNamespace(zone='post',centre=centre,axis=axis,radius=POST_RADIUS,taper=0.)


# Each goal's two posts and its bar.
GOALS={x: (post((x,34-3.66-POST_RADIUS,1.25),(0.,0.,1.25)),post((x,34+3.66+POST_RADIUS,1.25),(0.,0.,1.25)),
           post((x,34.,2.44+POST_RADIUS),(0.,3.66+2*POST_RADIUS,0.))) for x in (-POST_RADIUS,105+POST_RADIUS)}


def close(zones, others, reach):
    """Those of ``zones`` within ``reach`` of a ball round all ``others``."""
    span=lambda z: z.radius+abs(z.taper)+(math.hypot(*z.axis) if z.axis else 0.)
    middle=tuple(sum(z.centre[k] for z in others)/len(others) for k in range(3)); far=reach+max(math.dist(middle,z.centre)+span(z) for z in others)
    return [n for n,z in enumerate(zones) if z.radius!=STUD_TIP and math.dist(middle,z.centre)<far+span(z)]


def touches(a, b, was_a, was_b, ease, skip):
    """[(depth, unit normal from b to a, zone of a, where, zone of b, where, deepest
    the bodies may be let go, deepest the limbs may)] of two bodies' parts.

    What is deeper already than flesh gives, as limbs a pose had put there,
    gets no deeper, and limbs come out of it by ``ease``."""
    out=[]; reach=.06; same=len(a)==len(was_a) and len(b)==len(was_b)
    for i in close(a,b,reach):
        for j in close(b,[a[i]],reach):
            x,y=a[i],b[j]; now=nearest(x,y,reach)
            if not now or skip(x,y): continue
            then=nearest(was_a[i],was_b[j],reach) if same else ()
            was=max([0.]+[thick(was_a[i],s)+thick(was_b[j],t)-apart for s,t,_,apart in then])
            if then:
                s,t,line,apart=then[0]
                if sum(p*q for p,q in zip(line,now[0][2]))<0:
                    # Through each other since the last tick: back the way they came.
                    way=tuple(v/apart for v in line); now=[(*now[0][:2],way,sum(p*q for p,q in zip(now[0][2],way)))]
            gives=flesh(x)+flesh(y); firm=max(gives,was); loose=gives+(firm-gives)*ease
            for s,t,line,apart in now:
                size=math.hypot(*line); depth=thick(x,s)+thick(y,t)-apart
                if depth>min(firm,loose)-.03: out.append((depth,tuple(v/size for v in line),x,s,y,t,firm,loose,depth-was if then else 0.))
    return out


def settle(rows):
    """Go over every row [what is wanted, [(its value now, how much of it
    counts, how readily it moves, where to keep it)], most, given so far]
    until each has what it wants: shared by all that can give there, the
    lightest most, and what one has given the next takes into account
    (projected Gauss-Seidel). None ever pulls."""
    for _ in range(ROUNDS):
        worst=0.
        for row in rows:
            want,own,most,given,after=row
            gives=sum(j*j*by[k] for _,by,k,j in own)
            if gives<1e-9: continue
            left=want-sum(j*go[k] for go,_,k,j in own); more=clamp(given+left/gives,0.,most)-given
            if not more: continue
            row[3]+=more; worst=max(worst,abs(more)*gives)
            for go,by,k,j in own: go[k]+=more*j*by[k]
            for limit in after: limit()
        if worst<NEAR: break


def resolve(bodies, contacts, speeds, dt):
    """Settle every contact of the tick together. Returns [(one, other,
    impulse (x, y, z) on one, where, their two parts, what turns each)] of what
    reached the hips."""
    brakes,rows=[],[]
    for one,other,(depth,normal,x,s,y,t,firm,loose,_) in contacts:
        at=on_bone(x,s) if x.axis else x.centre; own=[]; room=flesh(x)+flesh(y)-depth; light=0.
        for key,zone,on,sign in ((one,x,s,1.),(other,y,t,-1.)):
            if key is None: continue
            body=bodies[key]; way=[(body,k,j) for k,j in body.rows(zone,on,at,normal,sign) if one!=other or k>5]; own+=way
            room+=body.bends_left*bending(zone.zone)*(not body.fallen); light+=1/body.player.mass
        limbs=[(body,k,j) for body,k,j in own if k>5]; hips=[]; turns=[0.,0.]; most=math.inf
        for n,(key,sign) in enumerate(((one,1.),(other,-1.))):
            if key is not None and not limbs and any(k<2 for _,k,_ in own):
                # (A limb with room to give is shoved aside, and what that takes
                # is no push on the bodies: theirs is the spring's, push_apart.)
                # What presses up lifts, however little of it goes along the turf.
                (px,py),(nx,ny,nz)=bodies[key].player.middle,normal; side,_,part=(x,y)[n].zone.partition('_'); mx,my,_=at
                if part in ('foot','shin','thigh'):
                    # Through a leg it comes at the hip, which swivels, and is no more than the hip's muscles hold.
                    hip=bodies[key].hips[side]; mx,my,_=hip; most=min(most,HIP_HOLDS*bodies[key].player.mass*dt/max(math.dist(hip,at),1e-6))
                turns[n]=sign*((mx-px)*ny-(my-py)*nx)
                hips+=[(speeds[key],bodies[key].by_hips,k,j) for k,j in enumerate((sign*nx,sign*ny,sign*nz,turns[n]))]
        what=(one,other,normal,at,(x.zone,y.zone),turns)
        closing=-sum(j*v[k] for v,_,k,j in hips)
        if depth>0 and closing>0:
            # What the spring between them (push_apart) will not stop in the
            # room left, flesh and backs do, at the least force that does.
            gives=flesh(x)+flesh(y); stops=(CONTACT_STIFFNESS if x.zone in FIRM and y.zone in FIRM else LIMB_STIFFNESS)*max(0.,gives*gives-depth*depth)*light
            more=(closing*closing-stops)*dt/(2*max(room,1e-4))
            if more>0: brakes.append([-max(0.,closing-more/(1+more/closing)),hips,most,0.,(),what])
        rows.append([depth-firm,[(body.go,body.by,k,j) for body,k,j in own],math.inf,0.,[body.limit for body in {id(b): b for b,*_ in own}.values()],what,hips,limbs])
        # (One on top of another's boot, neither of which can rise, stays on it.)
        if hips and all(k in (0,1,3) for _,k,_ in own) and math.hypot(*normal[:2])<.3: rows.pop(); continue
        if loose<firm: rows.append([min(depth-loose,GIVE_SPEED*dt),*rows[-1][1:5],None,(),()])
    before={key:list(v) for key,v in speeds.items()}
    pushed=[row[:5] for row in brakes]; settle(pushed)
    for key,body in bodies.items():
        for k in range(4):
            if body.by[k]: body.go[k]+=(speeds[key][k]-before[key][k])*dt
    given=[row[:5] for row in rows]; settle(given)
    # A limb that is still pressed too deep has nowhere to go.
    stuck={(body.key,(k-6)//3) for row,done in zip(rows,given) for body,k,_ in row[7] if k>5 and row[5] and row[0]-sum(j*go[k] for go,_,k,j in row[1])>2*NEAR}
    return stuck,[(one,other,tuple(done[3]*n for n in normal),at,parts,tuple(done[3]*t for t in turns)) for (one,other,normal,at,parts,turns),done in
            zip([row[5] for row in brakes],pushed) if done[3]>0]


def keep_apart(players, before, near, time, dt, speeds, skips):
    """(the players moved so that none is deeper in another, in a goalpost,
    or in itself than flesh gives, [(key, other, impulse (x, y, z)
    on key, where, the two parts, what turns each)] of the pushes that did it).

    ``speeds`` are how fast each goes across the turf, up (off its feet) and
    turns, [x, y, z, spin], and are changed. ``skips`` tells which two parts
    are left alone. Their poses are where they mean to be at ``time``; this is
    as far as the others let them. Limbs are moved first, then backs bend, then hips are
    held back: a limb at the end of its joints passes the push on."""
    ease=math.exp(-dt/GIVE_BACK)
    pushes=[]; players=dict(players); poses={}; was={}; held={}; gone={}; flew=set()
    def pose(key):
        if key not in poses: poses[key]=body_zones(key,players[key],time)
        return poses[key]
    pairs=[(a,b) for a in near for b in near[a] if str(a)<str(b)]
    goals={key: GOALS[min(GOALS,key=lambda x: abs(x-p.position[0]))] for key,p in players.items()
           if min(abs(p.position[0]-x) for x in GOALS)<1.5 and abs(p.position[1]-34)<5.5}
    keys={k for pair in pairs for k in pair}|goals.keys()|{k for k,p in players.items() if p.dive is not None and p.dive.fall}
    for key in keys: was[key]=body_zones(key,before[key],time-dt)
    # What meets in a tick has come no further into each other than it closed.
    most={key: (GIVE_SPEED+max([math.dist(speeds[key][:2],speeds[k][:2]) for pair in pairs if key in pair for k in pair]+[math.hypot(*speeds[key][:2])]))*dt for key in keys}
    for tries in range(8):
        contacts=[]
        for a,b in pairs: contacts+=[(a,b,c) for c in touches(pose(a),pose(b),was[a],was[b],ease,lambda x,y: skips(a,x,b,y))]
        for key,frame in goals.items(): contacts+=[(key,None,c) for c in touches(pose(key),frame,was[key],frame,ease,lambda x,y: False)]
        for key in keys:
            uppers={id(next(z for z in pose(key) if z.zone==side+'_arm')) for side in ('left','right')}
            for i,x in enumerate(pose(key)):
                if x.zone in TRUNK or x.radius==STUD_TIP: continue
                for y in pose(key)[:i]+tuple(z for z in pose(key)[i+1:] if z.zone in TRUNK):
                    if y.radius==STUD_TIP or one_limb(x.zone,y.zone,id(x) in uppers): continue
                    gives=flesh(x)+flesh(y)
                    contacts+=[(key,key,(thick(x,s)+thick(y,t)-apart,tuple(v/apart for v in line),x,s,y,t,gives,gives,0.)) for s,t,line,apart in nearest(x,y,0.)]
        if not any(depth>loose+NEAR for *_,(depth,*_,loose,_) in contacts): break
        for a,b,(*_,deeper) in contacts:
            for key in (a,b):
                if a!=b and key is not None: most[key]=max(most[key],GIVE_SPEED*dt+deeper)
        bodies={key: Moves(key,players[key],pose(key),time,held.get(key,()),gone.setdefault(key,(0.,0.,0.)),most[key]) for key in keys}
        stuck,given=resolve(bodies,contacts,speeds,dt); pushes+=given; flew|={key for key,body in bodies.items() if body.flies}
        for key,n in stuck: held.setdefault(key,set()).add(LIMBS[n])
        for key,body in bodies.items():
            if not any(body.go): continue
            gone[key]=tuple(a+b for a,b in zip(gone[key],(*body.go[:2],body.go[3])))
            old=pose(key); mx,my=players[key].middle; players[key]=body.moved(time); del poses[key]
            for (side,limb),first in body.free.items():
                # One its joints did not let go where it was pushed is as good as fixed.
                wanted=math.hypot(*body.go[first:first+3])
                if wanted<NEAR: continue
                end=next(n for n,z in enumerate(old) if z.zone==side+('_hand' if limb=='arm' else '_foot'))
                x,y,_=old[end].centre; carried=body.go[0]-body.go[3]*(y-my),body.go[1]+body.go[3]*(x-mx),body.go[2]
                went=sum((q-p-h)*g for p,q,g,h in zip(old[end].centre,pose(key)[end].centre,body.go[first:first+3],carried))/wanted
                if went<wanted/2: held.setdefault(key,set()).add((side,limb))
    for key in flew:
        gait=players[key].gait; players[key]=replace(players[key],gait=replace(gait,rise=(gait.rise[0],speeds[key][2],*gait.rise[2:])))
    return players,pushes
