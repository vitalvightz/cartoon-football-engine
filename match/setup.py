"""What a match starts with."""
import ball as ball_logic
import movement
import random
from collections import Counter
from league import table
from players import BENCHES, PROFILE_KEYS, ROSTERS, add_benches, add_universal_attributes
from tactics import START_SHAPES, TACTICS
from types import MappingProxyType
from utils import mean


class Setup:
    def prepare(self):
        """Everything a match starts with: random streams, squads, tactics, empty records."""
        add_benches(self.s); self.P=self.s['players']; self.detail=random.Random(f"{self.s['seed']}:{self.s['day']}:{self.h}:{self.a}:detail")

        self.shot_rng=random.Random(f"{self.s['seed']}:{self.s['day']}:{self.h}:{self.a}:shots")
        self.shot_physics_rng=random.Random(f"{self.s['seed']}:{self.s['day']}:{self.h}:{self.a}:shot_physics")
        self.shot_events=[]; self.pass_events=[]; self.dribble_events=[]; self.movement_events=[]; self.tackle_events=[]; self.defensive_events=[]; self.defense_rng=random.Random(self.r.getstate()[1][1])
        self.duel_rng=random.Random(f"{self.s['seed']}:{self.s['day']}:{self.h}:{self.a}:duels")
        self.aerial_rng=random.Random(f"{self.s['seed']}:{self.s['day']}:{self.h}:{self.a}:aerial")
        self.aerial_events=[]; self.goal_kick_team=None; self.next_restart=None; self.restart_events=[]; self.restart_rng=random.Random(f"{self.s['seed']}:{self.s['day']}:{self.h}:{self.a}:restarts"); self.kickoff_team=self.restart_rng.randrange(2)
        self.ball_state=ball_logic.BallState(); self.ball_events=[]; self.reset_counts=Counter(); self.reset_details=[]
        self.move_rng=random.Random(f"{self.s['seed']}:{self.s['day']}:{self.h}:{self.a}:movement")
        self.pass_rng=random.Random(f"{self.s['seed']}:{self.s['day']}:{self.h}:{self.a}:passes")
        self.physics_rng=random.Random(f"{self.s['seed']}:{self.s['day']}:{self.h}:{self.a}:pass_physics")
        self.touch_rng=random.Random(f"{self.s['seed']}:{self.s['day']}:{self.h}:{self.a}:touches")
        self.delivery_shadow_rng=random.Random(f"{self.s['seed']}:{self.s['day']}:{self.h}:{self.a}:delivery_shadow")
        self.cross_physics_rng=random.Random(f"{self.s['seed']}:{self.s['day']}:{self.h}:{self.a}:cross_physics")

        self.difficulty={'through_ball':-.12,'switch':-.07,'chipped':-.08,'backheel':-.12,'cutback':-.05,'backward':.04,'layoff':.02}

        self.discipline_rng=random.Random(f"{self.s['seed']}:{self.s['day']}:{self.h}:{self.a}:discipline")
        self.sides=[self.h,self.a]; self.line=[]; self.benches=[]; self.used=[0,0]; self.windows=[set(),set()]; self.entered={}; self.reserve={}; self.stats={}; self.events=[]; self.score=[0,0]; self.xg=[0.,0.]; self.poss=[0,0]; self.goals=[]
        self.pick_squads()
        self.shapes=[START_SHAPES[t] for t in self.sides]; self.assignments=[{},{}]; self.phase_assignments=[{},{}]; self.phase_shapes=[{},{}]; self.last_change=[0,0]; self.shape_keys=[None,None]; self.recent=[[],[]]; self.turnovers=[[],[]]; self.instructions=[None,None]; self.instruction_start=[0,0]; self.transition=None; self.coordinated=Counter()
        # Saved leagues from before stature existed estimate it the same way.
        self.variation={k:self.r.gauss(0, 5.5-.15*self.p(k)["consistency"]) for keys in self.line for k in keys}
        self.referee=self.detail.uniform(.85,1.15)
        self.direct=[1-TACTICS[t][0] for t in self.sides]; self.press=[TACTICS[t][1] for t in self.sides]; self.aerial_losses=[0,0]
        # Independent width preference: neutral until a team-specific tactic is configured.
        self.width_preference=[.65,.65]
        self.zones=[Counter(),Counter()]
        self.tracking=set(); self.clearance_chance=None
        self.movement_positions=[{},{}]
        self.movement_targets=[{},{}]
        self.physical_players={}
        self.physical_states=MappingProxyType(self.physical_players)
        self.shadow_time=None; self.shadow_samples=0; self.shadow_error=0.; self.shadow_max_error=0.; self.shadow_max_speed=0.; self.shadow_max_excess=0.; self.shadow_seconds=0.
        self.shadow_errors=[]; self.target_jumps=[]; self.worst=[]; self.tick_metrics=Counter()
        self.target_errors=[]
        self.shadow_limits=dict(top=8.,accel=4.,brake=6.,turn_rate=None,side_speed=movement.SIDE_SPEED_SHARE*8.,back_speed=movement.BACK_SPEED_SHARE*8.)
        # V2 physical attribute contract. Ratings are normalised to 0-1 at 99.
        # Tiredness is left to fatigue() below, which would otherwise count it twice.
        self.sprint_load={}; self.physical_states_at_commit={}; self.wet={}; self.air=ball_logic.DEFAULT_ATMOSPHERE

        self.clearance_recovery=None
        standings=table(self.s)
        self.ranks={row['club']:i for i,row in enumerate(standings)}
        self.points={row['club']:row['Pts'] for row in standings}
        self.strength=[mean([int(x.rsplit(':',1)[1]) for x in ROSTERS[t].split(',')]) for t in self.sides]
        self.waste_rng=random.Random(f"{self.s['seed']}:{self.s['day']}:{self.h}:{self.a}:game_management")
        self.possession_team=self.kickoff_team; self.holder=None
        self.clock=0.0; self.timing_rng=random.Random(f"{self.s['seed']}:{self.s['day']}:{self.h}:{self.a}:timing"); self.sequence_lengths=[]

    def pick_squads(self):
        """Choose each side's eleven and bench, and open their records."""
        for t in self.sides:
            keys=[]
            bench=[t+'/'+entry.split(':')[0] for entry in BENCHES[t].split(',')]
            available=[]
            for key in bench:
                q=self.P[key]
                if not q['ban'] and not q['injury']: available.append(key)
                q['ban']=max(0,q['ban']-1); q['injury']=max(0,q['injury']-1); q['fitness']=min(100,q['fitness']+35)
            unavailable_reserves=set()
            for key,q in self.P.items():
                if key.startswith(t+'/') and '/reserve' in key:
                    if q['ban'] or q['injury']: unavailable_reserves.add(key)
                    q['ban']=max(0,q['ban']-1); q['injury']=max(0,q['injury']-1)
                    q['fitness']=min(100,q['fitness']+35)
            for k in self.s['teams'][t]:
                picked=self.P[k]; picked['fitness']=min(100,picked['fitness']+35)
                if picked['ban'] or picked['injury']:
                    picked['ban']=max(0,picked['ban']-1); picked['injury']=max(0,picked['injury']-1)
                    groups=[('CB','LB','RB'),('CM','DM','AM'),('LW','RW','LM','RM','ST')]
                    compatible=[b for b in available if self.P[b]['pos']==picked['pos'] or any(picked['pos'] in g and self.P[b]['pos'] in g for g in groups)]
                    if compatible:
                        b=max(compatible,key=lambda b:(self.P[b]['pos']==picked['pos'],self.P[b]['ovr']))
                        available.remove(b); keys.append(b); self.stats[b]=Counter(minutes=0); continue
                    slot=k+'/reserve' 
                    while slot in unavailable_reserves:
                        slot+='/cover'
                    if slot not in self.P:
                        pos=picked['pos']; rng=random.Random(slot)
                        q=dict(name=f"Academy {pos} ({picked['name']})" + (f" #{slot.count('/cover')+1}" if slot.endswith('/cover') else ''),pos=pos,ovr=55,traits=[],fitness=100,form=0,ban=0,injury=0,yellows=0,goals=0,assists=0,apps=0,rating_sum=0,rated_apps=0)
                        q.update({attr:rng.randint(48,62) for attr in PROFILE_KEYS[:8]})
                        q['keeping']=55 if pos=='GK' else 15
                        q.update({attr:rng.randint(8,12) for attr in PROFILE_KEYS[9:]})
                        add_universal_attributes(q,slot)
                        self.P[slot]=q
                    k=slot
                keys.append(k); self.stats[k]=Counter(minutes=0)
            self.line.append(keys); self.benches.append(available)
