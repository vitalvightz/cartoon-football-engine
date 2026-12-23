"""Ratings and the match record."""
from collections import Counter
from ratings import match_rating
from utils import clamp


class Reporting:
    def report(self):
        """Ratings, bans, form, and the match record."""
        self.coordinated["max_build_up_actions"]=max(self.sequence_lengths,default=0)
        self.coordinated["long_build_up_sequences"]=sum(n>=10 for n in self.sequence_lengths)
        ratings={}
        for k,st in self.stats.items():
            st['shots_off_target']=st['shots']-st['on_target']-st['shots_blocked']
            if self.p(k)['pos']=='GK': st['clean_sheet']=int(st['goals_conceded']==0 and st['minutes']>=60)
        for k,st in self.stats.items():
            q=self.p(k); self.i=0 if k.startswith(self.h+'/') else 1
            rating=match_rating(st,q['pos'],self.score[self.i],self.score[1-self.i])
            ratings[k]=round(rating,1)
            if st['yellow']==1 and not st['second_yellow'] and q['yellows']>=5:
                q['ban']=max(q['ban'],1); q['yellows']-=5
            if k in self.P:
                q['apps']+=1; q['rated_apps']+=1; q['rating_sum']+=ratings[k]; q['goals']+=st['goals']; q['assists']+=st['assists']; q['form']=clamp(.60*q['form']+(1.0+.01*q['ambition'])*(rating-6.8),-3,3)
        self.advance_shadow(self.clock,'match_end')
        def distribution(values):
            if not values: return {}
            ordered=sorted(values)
            return {str(q):ordered[round((len(ordered)-1)*q)] for q in (.5,.95,.99,1.)}
        team_stats={t:dict(sum((Counter(st) for k,st in self.stats.items() if k.startswith(t+'/')),Counter())) for t in self.sides}
        return dict(physics_shadow=dict(reset_counts=dict(self.reset_counts),movement_enabled=self.shadow_movement,movement_samples=self.shadow_samples,mean_position_error_m=self.shadow_error/max(1,self.shadow_samples),max_position_error_m=self.shadow_max_error,max_speed_ms=self.shadow_max_speed,max_displacement_excess_m=self.shadow_max_excess,simulated_seconds=self.shadow_seconds,tick_metrics=dict(self.tick_metrics),position_error_distribution=distribution(self.shadow_errors),active_or_pending_target_error_distribution=distribution(self.target_errors),target_jump_distribution=distribution(self.target_jumps),target_changes=len(self.target_jumps),worst_discrepancies=self.worst,reset_details=self.reset_details),ball_events=self.ball_events,final_ball_xy=list(self.ball_state.position[:2]),restart_events=self.restart_events,aerial_events=self.aerial_events,defensive_events=self.defensive_events,tackle_events=self.tackle_events,dribble_events=self.dribble_events,movement_events=self.movement_events,pass_events=self.pass_events,shot_events=self.shot_events,coordinated=dict(self.coordinated),tactical_evidence=dict(shots=self.recent,turnovers=self.turnovers),phase_formations=dict(zip(self.sides,self.phase_shapes)),formations=dict(zip(self.sides,self.shapes)),zones={t:dict(self.zones[i]) for i,t in enumerate(self.sides)},team_stats=team_stats,day=self.s['day']+1,home=self.h,away=self.a,score=self.score,xg=[round(x,2) for x in self.xg],possession=[round(100*x/max(1,sum(self.poss))) for x in self.poss],goals=self.goals,events=self.events,ratings=ratings,stats={k:dict(v) for k,v in self.stats.items()})
