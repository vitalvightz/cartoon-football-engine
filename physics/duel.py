"""A ground duel from start to finish."""
import math
from ball import BALL_RADIUS, DEFAULT_SURFACE, PHYSICS_DT
from utils import replace
from movement import resolve_player_normal_contact
from . import settings
from .zones import body_zones
from .touch import consume_deliberate, still_struck
from .tick import advance_tick
from .possession import Possession, resolve_contact
from .tackles import challenge_contact
from .steering import ball_goal, follow_ball, rolls_to, runs_into
from .carry import plan_carry_touch, plan_ground_touch

# How often it is looked at who else might get to the ball (ticks).
LOOK_ROUND=24
# How often a player without the ball thinks again (ticks, so 60 times a second); a touch or a change of owner has it do so at once.
# Whoever has the ball looks for its next touch every tick: the moment for one in a turn is that short.
THINK_AGAIN=4
# Nominal carrying-touch limb duration (s), as the carrier has always used.
CARRY_TOUCH=.20


class GroundDuel:
    """A ground duel as it stands: the ball, the bodies and who has control."""

    def __init__(self, ball, players, carrier, defender, target, technique, quality, delays, limits, time_origin, mass_bound, surface, stability, controlled_start):
        self.ball = ball
        self.carrier = carrier
        self.defender = defender
        self.target = target
        self.technique = technique
        self.quality = quality
        self.delays = delays
        self.limits = limits
        self.time_origin = time_origin
        self.mass_bound = mass_bound
        self.surface = surface
        self.players=dict(players)
        self.stability=stability or {}
        self.now=time_origin+self.ball.elapsed
        initial=self.players[carrier].position
        self.direction=(target[0]-initial[0],target[1]-initial[1])
        length=math.hypot(*self.direction)
        self.direction=tuple(x/length for x in self.direction) if length else (math.cos(self.players[carrier].facing),math.sin(self.players[carrier].facing))
        self.events=(); self.struck={}; self.contacts=[]; self.incidents=[]; self.last=None; self.terminal=None
        self.control=Possession(carrier if controlled_start else None)
        self.consumed={}; self.planned={}
        if controlled_start:
            # The previous action already resolved contact with the holder.
            # Re-enable each part as soon as the existing release test clears it,
            # and, as for any contact resolved in this trace, as soon as it closes on the ball (a stroke carried over from the
            # previous action must collide, not pass through).
            self.struck={(carrier,z.zone):None for z in body_zones(carrier,self.players[carrier],self.now)}
        self.tackle_contacts=[]
        self.order=tuple(self.players); self.away={}; self.thoughts={}; self.looked=self.now; self.look_at=self.ball.ticks

    def look_round(self):
        """Leave whoever can not get to the ball before the next look out of the ticks: they only run on, and catch up here.

        A connected body also meets other bodies, so then everybody stays in."""
        if settings.CONNECTED_LEG_GEOMETRY: return
        for key,player in self.away.items(): self.players[key]=player.advance(self.looked,self.now,**self.limits)
        self.away={}; self.looked=self.now; self.look_at=self.ball.ticks+LOOK_ROUND
        involved={self.carrier,self.defender,self.control.owner,*(event['player'] for event in self.contacts)}
        for key,player in list(self.players.items()):
            # Until a contact, the ball gets no faster than all its spin could make it; the reach is the tick's own (tick.cpp).
            pace=math.hypot(*self.ball.velocity)+BALL_RADIUS*math.hypot(*self.ball.spin)+1+max((player.capacity or {}).get('top',0.),self.limits['top'],math.hypot(*player.state[2:]))
            reach=2*player.height+BALL_RADIUS+pace*(LOOK_ROUND+1)*PHYSICS_DT
            if key not in involved and max(abs(a-b) for a,b in zip(player.position,self.ball.position))>reach:
                self.away[key]=self.players.pop(key)

    def plan_actions(self):
        """What carrier and defender do next."""
        for key,action in ((self.carrier,'dribble_touch'),(self.defender,'tackle_contact')):
            self.plan_action(key,action)

    def plan_action(self,key,action):
        """Set one player on its next touch or tackle, unless it is in the middle of one."""
        if key==self.defender and self.technique in ('contain','shoulder'):
            player=self.players[key]
            target_point=tuple(b+d*(.8 if self.technique=='contain' else .4) for b,d in zip(self.ball.position[:2],self.direction))
            facing=math.atan2(self.ball.position[1]-player.position[1],self.ball.position[0]-player.position[0])
            if player.pending is None and (self.ball.ticks%24==0):
                self.players[key]=player.target(target_point,facing,self.now,self.delays[key])
            return
        player=self.players[key]
        # Revalidate a committed but unstarted touch: between contacts the
        # ball forecast is deterministic, so a plan is stale only if a
        # contact changed the ball after it was made. A limb already in
        # motion is not cancelled (that would teleport it).
        if (player.control is not None and self.now<player.control.ready_at
                and self.planned.get(key,0)<len(self.contacts)):
            player=replace(player,control=None)
        if (player.control is not None and self.now<player.control.end_at or
                player.dive and self.now<player.dive.ready_at):
            return
        seen=(len(self.contacts),self.control.owner); until,thought=self.thoughts.get(key,(0,None))
        if self.control.owner!=key and self.ball.ticks<until and seen==thought: return
        self.thoughts[key]=(self.ball.ticks+THINK_AGAIN,seen)
        # Move towards the loose ball until control, then keep tactical intent.
        if key==self.carrier and self.control.owner==self.carrier:
            aim=self.direction
            destination=None
        else:
            aim=self.direction if key==self.carrier else tuple(-x for x in self.direction)
            destination=tuple(b-.12*d for b,d in zip(self.ball.position[:2],aim))
        # Reaction delay models response to an external change. A holder
        # executing their own carry is not reacting, so their run and
        # touch start together; delay applies once control is lost.
        delay=0. if (key==self.carrier and self.control.owner==self.carrier) or self.contacts else self.delays[key]
        if destination is None:
            # In control, run with the ball, not past it: a foot behind
            # where it will be one touch duration ahead.
            player=follow_ball(key,player,self.ball,self.now+CARRY_TOUCH,math.atan2(aim[1],aim[0]),
                               time_origin=self.time_origin,surface=self.surface)
        else:
            player=player.target(destination,math.atan2(aim[1],aim[0]),self.now,delay)
        if key==self.carrier:
            touched,placement=plan_carry_touch(
                self.ball,player,key,aim,quality=self.quality[key],delay=delay,limits=self.limits,
                time_origin=self.time_origin,surface=self.surface,duration=CARRY_TOUCH,
                swing_limit=self.limits['top']*(.4+.6*self.quality[key]),pace_target=self.target)
            # No touch is achievable on the current run: move to where the
            # planned contact is reachable instead of running away from it,
            # unless the ball's own roll already ends at the goal: then its
            # deceleration is the brake, and the run stays with it rather
            # than going through it to reach the far side.
            if placement is not None:
                placed=player.target(placement[0],placement[1],self.now,delay)
                if (rolls_to(self.ball,ball_goal(key,player,self.target,math.atan2(aim[1],aim[0]),self.now,self.ball.position),self.surface,player.height)
                        or runs_into(key,placed,self.ball,self.now,CARRY_TOUCH,time_origin=self.time_origin,surface=self.surface,limits=self.limits)):
                    placement=None
            self.players[key]=placed if placement is not None else touched
        else:
            self.players[key]=plan_ground_touch(self.ball,player,key,aim,action=action,quality=self.quality[key],
                                           delay=delay,limits=self.limits,time_origin=self.time_origin,surface=self.surface,
                                           technique=self.technique,balance=self.stability.get(key,.5),
                                           others={self.carrier:self.players[self.carrier]} if settings.CONNECTED_LEG_GEOMETRY else None)
        self.planned[key]=len(self.contacts)

    def note_challenge(self):
        """Where the ball was as the challenge came in, and the bump of a shoulder."""
        if self.incident:
            # Interpolate the actual ball segment containing the challenge.
            a=(self.previous_ball.elapsed,self.previous_ball.position)
            for b in [(event['time'],event['position']) for event in self.events]+[(self.ball.elapsed,self.ball.position)]:
                at=self.incident['time']-self.time_origin
                if at<=b[0]+1e-10:
                    f=min(1.,max(0.,(at-a[0])/(b[0]-a[0]))) if b[0]>a[0] else 0.
                    self.incident['ball_position']=tuple(x+f*(y-x) for x,y in zip(a[1],b[1]))
                    break
                a=b
            self.incidents.append(self.incident)
            if self.technique=='shoulder' and not settings.CONNECTED_LEG_GEOMETRY:
                # Effective resistance from strength and balance.
                ma=.75+.5*self.stability.get(self.defender,.5)
                mb=.75+.5*self.stability.get(self.carrier,.5)
                self.players[self.defender],self.players[self.carrier]=resolve_player_normal_contact(
                    self.players[self.defender],self.players[self.carrier],self.incident['normal'][:2],ma,mb)

    def meet_ball(self):
        """Settle each contact with the ball, up to one that ends the duel."""
        for event in self.events:
            event=consume_deliberate(event,self.players,self.consumed)
            if event['kind']=='player_contact':
                if event.get('action')=='tackle_contact' and event['player']==self.defender and self.control.owner==self.carrier:
                    self.tackle_contacts.append(event)
                # As in trace_contact_response, only a deliberate action
                # confers control; reach alone decides whether it continues.
                self.control.contact(event,event.get('action') in ('dribble_touch','foot_control','sole_control','ground_receive','tackle_contact'))
                self.contacts.append(event);self.last=event
                self.ball=resolve_contact(self.ball,event,self.mass_bound,self.surface,self.players,self.time_origin+self.ball.elapsed)
                self.struck[event['player'],event['zone']]=self.ball.elapsed
            elif event['kind'] not in ('ground','goal_frame'):
                self.terminal=event
                break


def trace_ground_duel(ball,players,carrier,defender,*,target,technique,quality,delays,limits,
                      time_origin=0.,mass_bound='max_mass',max_ticks=480,surface=DEFAULT_SURFACE,stability=None,controlled_start=False,arrive=1.):
    """Continuous ground contest on the same clock. No attachment or result roll.

    A controlled start ends once the controlling carrier is within ``arrive``
    metres of the target (None: run the whole horizon, so arrival can be held)."""
    duel = GroundDuel(ball, players, carrier, defender, target, technique, quality, delays, limits, time_origin, mass_bound, surface, stability, controlled_start)
    previous_owner=duel.control.owner; possession=[]; samples=[]
    deadline=duel.ball.ticks+max_ticks
    for _ in range(max_ticks*(len(duel.players)+1)+1):
        duel.now=time_origin+duel.ball.elapsed
        if duel.ball.ticks>=deadline and duel.ball.tick_fraction==1: break
        if duel.ball.ticks>=duel.look_at or duel.events: duel.look_round()
        duel.plan_actions()
        duel.struck=still_struck(duel.ball,duel.players,duel.struck,duel.now,limits)
        before=duel.players;duel.previous_ball=duel.ball
        duel.ball,duel.players,duel.events=advance_tick(duel.ball,duel.players,limits=limits,time_origin=time_origin,
                                        body_contacts=True,exclude_zones=duel.struck,surface=surface)
        time=time_origin+duel.ball.elapsed
        duel.incident=challenge_contact(defender,carrier,before,duel.players,duel.now,time,technique,limits=limits)
        duel.note_challenge()
        duel.meet_ball()
        if duel.terminal:
            duel.control.lose()
            break
        owner=duel.control.update(duel.ball,duel.players,time,limits)
        if owner!=previous_owner:
            possession.append(dict(time=duel.ball.elapsed,player=owner));previous_owner=owner
        if controlled_start:
            # One sample per physical segment, including fractional contact ticks.
            samples.append((time-duel.now,math.dist(before[carrier].position,duel.players[carrier].position),
                            math.hypot(*duel.players[carrier].state[2:]),owner,
                            math.dist(duel.players[carrier].position,duel.ball.position[:2]),
                            math.dist(duel.players[defender].position,duel.ball.position[:2])))
            if owner and (owner!=carrier or arrive is not None and math.dist(duel.players[carrier].position,target)<arrive): break
    else:
        raise RuntimeError('Ground contest exceeded its event budget')
    duel.now=time_origin+duel.ball.elapsed; duel.look_round()
    players={k:duel.away.get(k) or duel.players[k] for k in duel.order}
    return duel.ball,players,dict(terminal=duel.terminal,controlled_by=duel.control.owner,contacts=tuple(duel.contacts),
                             samples=samples,incidents=tuple(duel.incidents),possession=tuple(possession),tackle_contacts=tuple(duel.tackle_contacts),last_touch=duel.last['player'] if duel.last else None)
