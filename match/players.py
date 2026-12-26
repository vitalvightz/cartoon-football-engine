"""Player lookups: ratings, roles, positions, tiredness, body limits."""
import ball as ball_logic
import discipline
import math
import movement
import squads
import zlib
from dataclasses import replace
from players import choose_gait_style, estimate_height
from utils import clamp


class Players:
    def assign(self,keys,name):
        return squads.assign(self.players, keys, name)

    def refresh(self,t):
        return squads.refresh(self.shapes, self.phase_assignments, self.assignments, self.assign, self.line, self.players, self.phase_shapes, t)

    def role(self,k):
        return self.assignments[0].get(k,self.assignments[1].get(k,(self.players[k]['pos'],0,.1)))[0]

    def player(self,k): return self.reserve[k] if k in self.reserve else self.players[k]

    def stature(self,k): return self.player(k).get('height') or estimate_height(self.player(k),k)

    def gait_style(self,k): return self.player(k).get('gait_style') or choose_gait_style(self.player(k),k)

    def eff(self,k,attr):
        return squads.eff(self.player, self.score, self.variation, self.entered, self.minute, self.role, k, attr)

    def choose(self,keys,weights): return self.dice.match.choices(keys,weights=[max(.01,w) for w in weights],k=1)[0]

    def has(self,k,t): return t in self.player(k)['traits']

    def lane(self,k):
        pos=self.role(k)
        return -1 if pos in ('LW','LM','LB') else 1 if pos in ('RW','RM','RB') else 0

    def attack_width(self,k,team):
        pos,wide,depth=self.position(k,team,"attack")
        return wide if k in self.movement_positions[team] else math.copysign(.65+.33*self.width_preference[team],wide) if pos in ('LW','RW','LM','RM','LB','RB') and wide else wide

    def cue(self,k):
        # Visual reaction floor ~0.18 s (fastest measured pros ~0.19 s).
        w=.6*self.eff(k,'anticipation')/99+.4*self.eff(k,'decision')/99
        return .18+.20*(1-min(1.,w)),ball_logic.touch_spread(self.eff(k,'first_touch'),self.eff(k,'composure'))

    def jump_speeds(self,keys):
        return {k:math.sqrt(2*ball_logic.GRAVITY*self.leap(k)['height']) for k in keys}

    def rated(self,k,a):
        return self.player(k)[a]/99

    def fatigue(self,k,exponent):
        """Fatigue multiplier, applied once per capability (V2 section 8).

        Depletion reuses the per-minute match fitness (100 -> 35). Transient load is
        recent high-speed running: about six maximal efforts (~36 s) saturate it and
        it recovers with the ~45 s time constant of phosphocreatine resynthesis.
        """
        depletion=clamp((100-self.player(k)['fitness'])/65,0,1)
        combined=.8*depletion+.2*min(1.,self.sprint_load.get(k,0.)/36)
        max_loss=.42-.32*self.rated(k,'stamina')
        return 1-max_loss*(1-(1-combined)**exponent)

    def brake_taper(self,ratio):
        """k such that a full stop from top speed under P*(1-k*(v/top)^2) averages ratio*P."""
        low,high=1e-6,1-1e-9
        for _ in range(60):
            k=(low+high)/2
            if k/-math.log(1-k)>ratio: low=k
            else: high=k
        return k

    def capacity(self,k):
        """Individual movement limits for the shared integrator (V2 sections 3-5)."""
        pace,acc,agi,bal=(self.rated(k,a) for a in ('pace','acceleration','agility','balance'))
        top=5.0+5.6*pace**0.85
        a0=2.2+5.0*(3*acc**2-2*acc**3)
        speed,push,stop=self.fatigue(k,1.4),self.fatigue(k,1.6),self.fatigue(k,1.9)
        return dict(top=top*speed,side_speed=top*(.55+.10*agi)*speed,back_speed=top*(.55+.12*agi)*speed,
                    accel=a0*push,lateral_accel=a0*(.85+.25*agi+.10*bal)*push,
                    # Peak braking at low speed, tapering so a full stop from top speed still
                    # averages the V2 sustained value (Harper: ~3.9 m/s^2 over a full stop).
                    brake=1.3*a0*stop,brake_taper=self.brake_taper((.55+.06*agi+.04*bal)/1.3),
                    # gamma=2 reproduces elite 10 m / 30 m splits with a 0.5 m run-in.
                    falloff=2.,turn_rate=math.radians(180+320*agi),turn_slow=1.90-.50*bal)

    def leap(self,k):
        """Jump capability at take-off (V2 section 6). Stamina stands in for conditioning."""
        agi,bal=self.rated(k,'agility'),self.rated(k,'balance')
        return dict(height=(.25+.60*self.rated(k,'jumping_reach')**1.10)*self.fatigue(k,1.7),
                    recovery=.32+.78*(1-(.60*self.rated(k,'stamina')+.40*bal))**1.20,agility=agi,balance=bal)

    def physique(self,k):
        """What a match does not change about a body."""
        return dict(height=self.stature(k),mass=self.player(k).get('mass'),gait_style=self.gait_style(k),balance=self.player(k)['balance'],strength=self.player(k)['strength'],
                    luck=zlib.crc32(f"{self.season['seed']}:{self.season['day']}:{self.home}:{self.away}".encode()))

    def abilities(self,k):
        """What it does: tired footballers have lost 11-14% of their muscle
        strength by full time (Rampinini 2011, Brownstein 2017)."""
        return dict(capacity=self.capacity(k),leap=self.leap(k),reaction=self.cue(k)[0],freshness=self.fatigue(k,3.5),wet=self.wet.get(k,0.),
                    theatre=clamp(discipline.temptation(self.player(k),'simulation',judgement=self.eff(k,'decision')/100,composure=1.)-.5,0.,1.),
                    **{name:clamp(self.eff(k,a)/99,0.,1.) for name,a in (('reading','anticipation'),('judgement','decision'),('bravery','bravery'))})

    def sweat(self,k,tempo):
        """A minute's play on its kit, from the work that tires it: a tired
        player does less. It comes on damp from warming up, and half-time
        dries it a little."""
        stamina=self.rated(k,'stamina')
        if k not in self.wet: self.wet[k]=movement.wetness(0.,1/3,.6,self.air,stamina)
        elif self.minute==46: self.wet[k]=movement.wetness(self.wet[k],1/4,0.,replace(self.air,rain=0.),stamina)
        work=tempo/.28*self.fatigue(k,1.4)*(1+.5*min(1.,self.sprint_load.get(k,0.)/36))
        self.wet[k]=movement.wetness(self.wet[k],1/60,work,self.air,stamina)

    def stability(self,k):
        return .35+.61*(.45*self.rated(k,'balance')+.55*self.rated(k,'strength'))

    def position(self,k,team,phase):
        if self.physical_pass_limit is not None and k in self.physical_states:
            x,y=self.physical_states[k].position
            return self.role(k),(y-34)/34*(1 if team==0 else -1),(x if team==0 else 105-x)/105
        return self.movement_positions[team].get(k,self.phase_assignments[team][phase].get(k,(self.role(k),0,.5)))

    def defensive_width(self,k,team): return self.position(k,team,"defend")[1]

    def defensive_depth(self,k,team):
        return self.position(k,team,"defend")[2]

    def coverage(self,k,z,attacking,team):
        return movement.coverage(self.position, self.defensive_depth, self.eff, self.press, self.instructions, self.transition, k, z, attacking, team)

    def pressure_reach(self,k,team):
        return movement.pressure_reach(self.ball_state.position[:2], self.defensive_width, self.defensive_depth, self.eff, k, team)

    def anticipation(self,k):
        return (.6*self.player(k)['decision']+.4*self.player(k)['passing'])/100
