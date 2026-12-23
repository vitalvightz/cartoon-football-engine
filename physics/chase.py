"""Going after a ball nobody has: each player by his own lights."""
import math
from ball import BALL_RADIUS, PHYSICS_DT
from dataclasses import dataclass
from movement import _cover_time
from utils import GRAVITY, clamp, replace
from .hands import LOOK_ROUND
from .reach import leaps, plan_receiving_control, stands_at

# How a player reads a ball nobody has. He expects it to go on as he last saw
# it (Brenner & Smeets 2018; eNeuro 2022: people hardly foresee speeding up or
# slowing), but for what he knows of how passes die: here they lose about .43
# of their pace a second (8-25 m passes on this engine's turf). How much of
# that he allows for is how well he reads the game. He is unsure of the time
# and place of all he foresees by UNSURE of how far ahead it is (estimate),
# and looks no further than LOOKS_AHEAD (s; estimate).
PASSES_DIE,UNSURE,LOOKS_AHEAD=.43,.15,4.
# He takes the ball where it comes within TAKES of him (m), and guides his foot
# to it over the last AIMS seconds (estimates).
TAKES,AIMS=.3,.5
# Beaten to it, he closes the other down if he is there within a second of
# him, standing off that far (m), as the engine's pressing always has.
CLOSE_IN,STANDS_OFF=1.,1.15
# Footballers overrate their own reach (Mastering the moment, 2026): he misses
# this share of how tired his legs are (estimate).
OVERRATES=.25


def ball_ahead(seen, reading, now):
    """Where a player takes the ball to be, as a function of the seconds from ``now``."""
    at,(x,y,z),(vx,vy,vz)=seen; gone,dies=now-at,max(1e-3,PASSES_DIE*reading); high=max(0.,z-BALL_RADIUS)
    # In the air it only falls; that it will bounce on he does not work out.
    lands=(vz+math.sqrt(vz*vz+2*GRAVITY*high))/GRAVITY if high or vz>0 else 0.
    def place(t):
        t+=gone; air=min(t,lands); far=air+(1-math.exp(-dies*(t-air)))/dies
        return x+vx*far,y+vy*far,BALL_RADIUS+(max(0.,high+vz*t-GRAVITY/2*t*t) if t<lands else 0.)
    return place


def comes_nearest(was, then, spot):
    """(when, where) the ball is nearest ``spot`` on its way from one such place to the next."""
    (t,a),(u,b)=was,then; sx,sy=b[0]-a[0],b[1]-a[1]; long=sx*sx+sy*sy
    f=clamp(((spot[0]-a[0])*sx+(spot[1]-a[1])*sy)/long,0.,1.) if long else 1.
    return t+f*(u-t),tuple(p+f*(q-p) for p,q in zip(a,b))


def reckons(way, state, top, accel, brake, reach, delay, within=math.inf, spare=0., stops=False):
    """(in how long, where) a player reckons one at ``state`` meets a ball that
    goes along ``way``, no higher than ``reach``, or None if not ``within`` it:
    at a run, or if he ``stops`` having pulled up, with that share of the time to ``spare``."""
    x,y,vx,vy=state; x,y=x+vx*delay,y+vy*delay; speed=math.hypot(vx,vy); last=None
    stops=brake if stops else None; both=2*accel*brake/(accel+brake)
    def there(t,dx,dy,gap):
        """Whether he is, going all ways as he is now and not only towards the ball."""
        t=t*(1-spare)-delay
        if t<=0 or _cover_time(max(0.,gap-TAKES),top,accel,(vx*dx+vy*dy)/gap,stops)>t: return False
        if stops: return both*t>=speed and math.hypot(dx-vx*t/2,dy-vy*t/2)-TAKES<=(both*both*t*t-speed*speed)/(4*both)
        ex,ey=dx-vx*t,dy-vy*t
        return math.hypot(ex,ey)-TAKES<=(brake if ex*vx+ey*vy<0 else accel)/2*t*t
    for then in way:
        # Of each stretch of it, where it comes nearest him.
        t,point=then if last is None else comes_nearest(last,then,(x,y)); last=then
        if t>within: return None
        dx,dy=point[0]-x,point[1]-y; gap=math.hypot(dx,dy)
        if point[2]<=reach and gap-TAKES<=top*t and (gap<1e-9 and not speed or there(t,dx,dy,gap or 1e-9)): return t,point
    # It has all but stopped by then: he gets there when he gets there.
    if last is not None and last[0]>=LOOKS_AHEAD-1e-9 and last[1][2]<=reach:
        t,point=last; dx,dy=point[0]-x,point[1]-y; gap=math.hypot(dx,dy) or 1e-9
        t=max(t,delay+_cover_time(max(0.,gap-TAKES),top,accel,(vx*dx+vy*dy)/gap,stops))
        if t<=within: return t,point


@dataclass
class Chase:
    """What one player makes of a ball nobody has: his own, shown to no one."""
    delay: float            # his reaction time
    miss: tuple             # how far off his plan this touch will be (ball.touch_spread)
    team: int
    home: tuple | None = None       # where he is to be if he does not go
    crowd: int = 1          # how many of his side he is told to press with
    jump: float | None = None       # the speed he jumps at, without a ``leap``
    look: float = -math.inf         # when he next takes a look; inf: he is busy
    seen: tuple | None = None       # the ball as he last saw it: (when, place, velocity)
    leaves: float | None = None     # by when a mate he leaves it to should have had it
    goes: tuple | None = None       # (where, when, whether to win it) he means to meet it

    def chase(self, ball, key, players, teams, now, *, limits, time_origin, surface):
        """The next look of this player, ``key``, at a ball nobody has, and what he does about it.

        He goes by the ball as he last saw it, the others as he ``pictures`` them,
        taken for ordinary runners, and what he thinks his own legs can do; of
        what they mean to do he is given nothing, only their shirts (``teams``). He
        takes the ball if he reckons on being there first of his side and not after
        theirs; closes the other down if beaten to it; else holds his place."""
        player=players[key]; self.look=now+self.delay; command=player.control
        if (command is not None and now<command.end_at or player.dive is not None and now<player.dive.ready_at
                or player.jump is not None and now<player.jump.ready_at): return player
        if player.gait is None: player=player.takes_in(key,players,now)
        # He sees a ball his eyes are on; without a neck of its own, a body looks round as far as one could.
        x,y=(b-p for b,p in zip(ball.position,player.position))
        def in_view_of(x,y): return player.gaze is None and abs(math.remainder(math.atan2(y,x)-player.facing,math.tau))<LOOK_ROUND
        in_view=player.sees(ball) or in_view_of(x,y)
        before=self.seen
        if in_view: self.seen=now,ball.position,ball.velocity
        elif before is None: self.seen=now,ball.position,(0.,0.,0.)     # he knows where it was
        place=ball_ahead(self.seen,player.reading,now)
        if not in_view:
            there=place(0.)
            if in_view_of(*(b-p for b,p in zip(there,player.position))) or player.sees(replace(ball,position=there)):
                # He looks, and it is not there: he turns round to find it.
                self.goes=None
                return player.target(player.position,math.remainder(player.facing+LOOK_ROUND,math.tau),now,0.)
        # Only what he did not expect takes him his reaction time.
        delay=self.delay
        if before is not None:
            soon,thought=place(delay),ball_ahead(before,player.reading,now)(delay)
            if math.dist(soon,thought)<=BALL_RADIUS+UNSURE*math.dist(soon,ball.position): delay=0.
        way=[]
        for n in range(round(LOOKS_AHEAD*10)+1):
            point=place(n/10)
            if not (-BALL_RADIUS<=point[0]<=105+BALL_RADIUS and -BALL_RADIUS<=point[1]<=68+BALL_RADIUS): break
            way.append((n/10,point))
        own={**limits,**(player.capacity or {})}; top,push=(own[k]*(1+OVERRATES*(1-player.freshness)) for k in ('top','accel'))
        head=.95*player.height; leap=player.leap['height'] if player.leap else (self.jump or 0.)**2/(2*GRAVITY)
        # He sets off only after a ball he sees; if it is behind him he looks round first.
        mine=reckons(way,player.state,top,push,own['brake'],head+leap,delay) if in_view or self.goes else None; goes=None
        if mine is not None:
            t,point=mine; slack=UNSURE*t; ahead,soonest,theirs,known=0,math.inf,math.inf,[]
            for other,team in teams.items():
                who=player.pictures(other,players[other],now) if other!=key else None
                if who is None: continue
                known.append(who.state)
                his=reckons(way,who.state,limits['top'],limits['accel'],limits['brake'],.95*who.height,delay,t-slack if team==self.team else min(theirs,t+CLOSE_IN))
                if his is None: continue
                if team==self.team: ahead+=1; soonest=min(soonest,his[0])
                else: theirs=his[0]
            wins=t<=theirs+slack
            # He leaves it to a mate until he should have had it, and no longer.
            if ahead and self.leaves is None: self.leaves=now+self.delay+soonest*(1+UNSURE)
            if ahead and now>self.leaves: ahead=0
            if wins and not ahead:
                # With time on his hands he lets it come to feet that have stopped,
                # or else gives himself some to spare; only in a race does he cut it fine.
                # What he has set out to do he goes on with while it can still be done.
                # Nor does he let it go by to have it more than a second later.
                soon=theirs-slack; plans=[(way,min(soon,t+CLOSE_IN),UNSURE,stops) for stops in (True,False)]
                if self.goes and self.goes[2] and len(way)>1:
                    still=min((comes_nearest(a,b,self.goes[0]) for a,b in zip(way,way[1:])),key=lambda at:math.dist(at[1],self.goes[0]))
                    if math.dist(still[1],self.goes[0])<=BALL_RADIUS+UNSURE*math.dist(still[1],self.seen[1]):
                        plans=[*(((still,),soon,0.,stops) for stops in ((True,False) if self.goes[3] else (False,))),*plans]
                for along,by,spare,stops in plans:
                    meets=reckons(along,player.state,top,push,own['brake'],head,delay,by,spare,stops)
                    if meets: break
                goes=(meets or mine)[1],now+(meets or mine)[0],True,stops
            elif not wins and ahead<self.crowd and t<=theirs+CLOSE_IN: goes=point,now+t,False,True
        was,self.goes=self.goes,goes; eye=self.seen[1][:2]
        if goes is None:
            if self.home is None and in_view: return player
            return player.target(self.home or player.position,player.facing,now,delay,watch=eye)
        point,at,win,stops=goes
        # He watches it as he runs, then sets his feet for it. He goes on as he
        # was, unless it has moved by more than he is unsure of.
        left=at-now; sets=win and left<=AIMS; unset=(player.pending or player.active).watch is not None
        if not (sets and unset) and was is not None and was[2:]==goes[2:] and math.dist(was[0],point)<=BALL_RADIUS+UNSURE*math.dist(point[:2],eye):
            self.goes=(was[0],*goes[1:]); goal=player.pending or player.active
            if goal.arrival: player=player.target(goal.target,goal.facing,now,delay,expected_at=max(now,at),arrival=goal.arrival,watch=goal.watch)
        else:
            apart=math.dist(player.position,point[:2])
            facing=math.atan2(eye[1]-player.position[1],eye[0]-player.position[0]) if math.dist(eye,player.position)>.05 else player.facing
            if win:
                spot=stands_at(key,player,point,facing,now)
                # On his own side of whoever he sees heading there: a chest's width (.27 of height) off.
                for x,y,vx,vy in known:
                    there=x+vx*left,y+vy*left; clear,apart_now=.27*player.height,math.dist(there,player.position)
                    if apart_now and math.dist(there,spot)<clear: spot=tuple(a+(b-a)*clear/apart_now for a,b in zip(there,player.position))
            else: spot=tuple(b+(p-b)*min(1.,STANDS_OFF/apart) for b,p in zip(point,player.position)) if apart else player.position
            # In a race he meets it on the run, at the pace that gets him there.
            run=None if stops or not apart else tuple((b-p)/max(apart,1e-9)*min(top,apart/max(at-now,PHYSICS_DT)) for b,p in zip(point,player.position))
            player=player.target(spot,facing,now,delay,expected_at=max(now,at) if run else None,arrival=run,watch=None if sets else eye if stops else tuple(point[:2]))
        if not win: return player
        if point[2]>head and (own_jump:=next(iter(sorted(leaps(player,now,at,point[2]-head,delay,own,self.jump),key=lambda j:-j.speed)),None)):
            # He goes up when he has to, not before: until then he can still look again.
            wait=own_jump.launched_at-player.jump_lead(own_jump.speed)-now
            if wait>self.delay: self.look=min(self.look,now+wait-PHYSICS_DT); return player
            player=replace(player,jump=own_jump)
        elif left>AIMS: self.look=min(self.look,at-AIMS); return player
        if not in_view: return player
        return plan_receiving_control(ball,player,key,limits=limits,time_origin=time_origin,reaction_delay=delay,miss=self.miss,
                                      surface=surface,max_ticks=math.ceil((left+AIMS/2)/PHYSICS_DT))
