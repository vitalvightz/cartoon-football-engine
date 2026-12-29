"""Ratings and the match record."""
from collections import Counter
from ratings import match_rating
from utils import clamp


class Reporting:
    def report(self):
        """Ratings, bans, form, and the match record."""
        self.record.counts["max_build_up_actions"]=max(self.record.sequence_lengths,default=0)
        self.record.counts["long_build_up_sequences"]=sum(n>=10 for n in self.record.sequence_lengths)
        ratings={}
        for k,st in self.stats.items():
            st['progressive_passes']=st['geometric_progressive']
            st['progressive_passes_completed']=st['geometric_progressive_completed']
            st['shots_off_target']=st['shots']-st['on_target']-st['shots_blocked']
            if self.player(k)['pos']=='GK': st['clean_sheet']=int(self.score[1 if k.startswith(self.home+'/') else 0]==0 and st['minutes']==90 and not st['red'])
        for k,st in self.stats.items():
            q=self.player(k); i=0 if k.startswith(self.home+'/') else 1
            rating=match_rating(st,q['pos'],self.score[i],self.score[1-i])
            ratings[k]=round(rating,1)
            if st['yellow']==1 and not st['second_yellow'] and q['yellows']>=5:
                q['ban']=max(q['ban'],1); q['yellows']-=5
            if k in self.players:
                q['apps']+=1; q['rated_apps']+=1; q['rating_sum']+=ratings[k]; q['goals']+=st['goals']; q['assists']+=st['assists']; q['form']=clamp(.60*q['form']+(1.0+.01*q['ambition'])*(rating-6.8),-3,3)
        self.advance_shadow(self.clock,'match_end')
        def distribution(values):
            if not values: return {}
            ordered=sorted(values)
            return {str(q):ordered[round((len(ordered)-1)*q)] for q in (.5,.95,.99,1.)}
        # Only the report changes. Live substitutions and historical ratings
        # still use their existing legacy counters until their own review.
        reported_stats={k:Counter(st) for k,st in self.stats.items()}
        for k,st in reported_stats.items():
            if 'penalties_conceded' in st or k in self.record.penalty_offenders:
                st['penalties_conceded']=self.record.penalty_offenders[k]
            for field in list(st):
                if field=='passes_completed' or field.startswith('pass_') and field.endswith('_completed') or field in ('geometric_switch_completed','geometric_progressive_completed','progressive_passes_completed'):
                    st[field]=0
        for event in self.record.passes:
            if not event['completed']: continue
            st=reported_stats[event['player_id']]
            st['pass_'+event['technique']+'_completed']+=1
            if event['technique']!='throw_in' and event['stage']!='cross':
                st['passes_completed']+=1
            if event.get('switch'): st['geometric_switch_completed']+=1
            if event.get('progressive'):
                st['geometric_progressive_completed']+=1
                st['progressive_passes_completed']+=1
        reported_shots=[shot.copy() if shot.get('goal_against') else shot for shot in self.record.shots]
        for shot in reported_shots:
            if not shot.get('goal_against'): continue
            st=reported_stats[shot['player_id']]
            if shot['outcome']=='mishit':
                st['shots_mishit']-=1
                st['shots_off_target']-=1
            if shot['xg']>=.30: st['big_chances_missed']-=1
            if shot['type']=='penalty': st['penalties_missed']-=1
            last=shot['contact_shadow']['outcomes']['mid_mass']['last_touch']
            shot['outcome']='own_goal' if last.startswith(shot['team']+'/') else 'goal_against'
        team_stats={t:dict(sum((st for k,st in reported_stats.items() if k.startswith(t+'/')),Counter())) for t in self.sides}
        return dict(player_positions={k:self.player(k)['pos'] for k in self.stats},physics_shadow=dict(reset_counts=dict(self.shadow.reset_counts),movement_enabled=self.shadow_movement,movement_samples=self.shadow.samples,mean_position_error_m=self.shadow.error/max(1,self.shadow.samples),max_position_error_m=self.shadow.max_error,max_speed_ms=self.shadow.max_speed,max_displacement_excess_m=self.shadow.max_excess,simulated_seconds=self.shadow.seconds,position_error_distribution=distribution(self.shadow.errors),active_or_pending_target_error_distribution=distribution(self.shadow.target_errors),target_jump_distribution=distribution(self.shadow.target_jumps),target_changes=len(self.shadow.target_jumps),worst_discrepancies=self.shadow.worst,reset_details=self.shadow.reset_details),ball_events=self.record.ball_paths,final_ball_xy=list(self.ball_state.position[:2]),restart_events=self.record.restarts,aerial_events=self.record.aerials,loose_ball_duel_events=self.record.loose_ball_duels,defensive_events=self.record.defending,tackle_events=self.record.tackles,dribble_events=self.record.dribbles,movement_events=self.record.runs,pass_events=self.record.passes,shot_events=reported_shots,coordinated=dict(self.record.counts),tactical_evidence=dict(shots=self.record.recent_shots,turnovers=self.record.turnovers),phase_formations=dict(zip(self.sides,self.phase_shapes)),formations=dict(zip(self.sides,self.shapes)),zones={t:dict(self.record.zones[i]) for i,t in enumerate(self.sides)},team_stats=team_stats,day=self.season['day']+1,home=self.home,away=self.away,score=self.score,xg=[round(x,2) for x in self.record.xg],possession=[round(100*x/max(1,sum(self.record.possessions))) for x in self.record.possessions],possession_basis='attack_starts',possession_counts=list(self.record.possessions),goals=self.record.goals,events=self.record.events,ratings=ratings,stats={k:dict(v) for k,v in reported_stats.items()})
