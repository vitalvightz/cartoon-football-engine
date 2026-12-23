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
from .state import Dice, Record, Shadow


class Setup:
    def prepare(self,match_dice):
        """Everything a match starts with: squads, tactics, empty records."""
        add_benches(self.season); self.players=self.season['players']
        self.dice=Dice(self.season,self.home,self.away,match_dice); self.record=Record(); self.shadow=Shadow()
        self.sides=[self.home,self.away]; self.score=[0,0]; self.stats={}
        self.referee=self.dice.detail.uniform(.85,1.15)

        # Squads: who is on the pitch (line), on the bench, or made up to fill a gap (reserve).
        self.line=[]; self.benches=[]; self.reserve={}; self.used=[0,0]; self.windows=[set(),set()]; self.entered={}
        self.pick_squads()
        self.variation={k:self.dice.match.gauss(0, 5.5-.15*self.player(k)["consistency"]) for keys in self.line for k in keys}
        self.sprint_load={}; self.wet={}; self.air=ball_logic.DEFAULT_ATMOSPHERE

        # Tactics, by side.
        self.shapes=[START_SHAPES[t] for t in self.sides]; self.shape_keys=[None,None]
        self.assignments=[{},{}]; self.phase_assignments=[{},{}]; self.phase_shapes=[{},{}]
        self.direct=[1-TACTICS[t][0] for t in self.sides]; self.press=[TACTICS[t][1] for t in self.sides]; self.aerial_losses=[0,0]
        # Independent width preference: neutral until a team-specific tactic is configured.
        self.width_preference=[.65,.65]
        self.instructions=[None,None]; self.instruction_start=[0,0]; self.last_change=[0,0]
        standings=table(self.season)
        self.ranks={row['club']:i for i,row in enumerate(standings)}
        self.points={row['club']:row['Pts'] for row in standings}
        self.strength=[mean([int(x.rsplit(':',1)[1]) for x in ROSTERS[t].split(',')]) for t in self.sides]

        # Where everyone is: as the statistical match has it, and as bodies.
        self.movement_positions=[{},{}]; self.movement_targets=[{},{}]; self.tracking=set()
        self.physical_players={}; self.physical_states=MappingProxyType(self.physical_players); self.physical_states_at_commit={}
        self.limits=dict(top=8.,accel=4.,brake=6.,turn_rate=None,side_speed=movement.SIDE_SPEED_SHARE*8.,back_speed=movement.BACK_SPEED_SHARE*8.)

        # The ball, and who has it.
        self.clock=0.0
        self.ball_state=ball_logic.BallState()
        self.kickoff_team=self.dice.restarts.randrange(2)
        self.possession_team=self.kickoff_team; self.holder=None
        self.transition=None            # the side that has just won it
        self.next_restart=None; self.goal_kick_team=None
        self.clearance_chance=None      # (side, player) a poor clearance fell to
        self.clearance_recovery=None    # the side a clearance fell to

    def pick_squads(self):
        """Choose each side's eleven and bench, and open their records."""
        for t in self.sides:
            keys=[]
            bench=[t+'/'+entry.split(':')[0] for entry in BENCHES[t].split(',')]
            available=[]
            for key in bench:
                q=self.players[key]
                if not q['ban'] and not q['injury']: available.append(key)
                q['ban']=max(0,q['ban']-1); q['injury']=max(0,q['injury']-1); q['fitness']=min(100,q['fitness']+35)
            unavailable_reserves=set()
            for key,q in self.players.items():
                if key.startswith(t+'/') and '/reserve' in key:
                    if q['ban'] or q['injury']: unavailable_reserves.add(key)
                    q['ban']=max(0,q['ban']-1); q['injury']=max(0,q['injury']-1)
                    q['fitness']=min(100,q['fitness']+35)
            for k in self.season['teams'][t]:
                picked=self.players[k]; picked['fitness']=min(100,picked['fitness']+35)
                if picked['ban'] or picked['injury']:
                    picked['ban']=max(0,picked['ban']-1); picked['injury']=max(0,picked['injury']-1)
                    groups=[('CB','LB','RB'),('CM','DM','AM'),('LW','RW','LM','RM','ST')]
                    compatible=[b for b in available if self.players[b]['pos']==picked['pos'] or any(picked['pos'] in g and self.players[b]['pos'] in g for g in groups)]
                    if compatible:
                        b=max(compatible,key=lambda b:(self.players[b]['pos']==picked['pos'],self.players[b]['ovr']))
                        available.remove(b); keys.append(b); self.stats[b]=Counter(minutes=0); continue
                    slot=k+'/reserve' 
                    while slot in unavailable_reserves:
                        slot+='/cover'
                    if slot not in self.players:
                        pos=picked['pos']; rng=random.Random(slot)
                        q=dict(name=f"Academy {pos} ({picked['name']})" + (f" #{slot.count('/cover')+1}" if slot.endswith('/cover') else ''),pos=pos,ovr=55,traits=[],fitness=100,form=0,ban=0,injury=0,yellows=0,goals=0,assists=0,apps=0,rating_sum=0,rated_apps=0)
                        q.update({attr:rng.randint(48,62) for attr in PROFILE_KEYS[:8]})
                        q['keeping']=55 if pos=='GK' else 15
                        q.update({attr:rng.randint(8,12) for attr in PROFILE_KEYS[9:]})
                        add_universal_attributes(q,slot)
                        self.players[slot]=q
                    k=slot
                keys.append(k); self.stats[k]=Counter(minutes=0)
            self.line.append(keys); self.benches.append(available)
