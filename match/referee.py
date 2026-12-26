"""Fouls, cards, penalties and tempers."""
import discipline
import math
from utils import clamp


class Referee:
    def tempted(self,k,t,kind,chance):
        lead=abs(self.score[t]-self.score[1-t])
        return self.dice.discipline.random()<chance*discipline.temptation(self.player(k),kind,judgement=self.eff(k,'decision')/100,composure=self.eff(k,'composure')/100,
            booked=bool(self.stats[k]['yellow']),stake=clamp((self.minute-45)/45,0,1)*(1 if lead<=1 else .3),own_box=self.in_box(t))

    def breach(self,marker,victim,i,j,chance,options):
        """A foul he means to commit, if he is tempted, and the referee's part in it."""
        kind=self.dice.discipline.choices(list(options),list(options.values()))[0]
        if not self.tempted(marker,j,kind,chance): return False
        self.stats[marker]['deliberate_fouls']+=1
        if discipline.sees(kind,self.referee,self.dice.discipline.random()): return self.challenge_foul(marker,victim,kind,i,j,meant=True)
        self.stats[marker]['fouls_unseen']+=1
        return False

    def challenge_foul(self,marker,victim,kind,i,j,base=.26,meant=False):
        booked=bool(self.stats[marker]['yellow']); aggression=self.has(marker,'aggressive')
        risk=base*(1+.20*aggression+.14*(self.press[j]-.5))*((.25+.4*(20-self.player(marker)['professionalism'])/20) if booked else 1)
        if kind in ('aerial','second-ball','holding','push','tactical trip','obstruction','attacking holding') and self.in_box(j): risk*=.35
        if not meant and self.dice.discipline.random()>=risk: return False
        q=self.player(marker); st=self.stats[marker]
        st['fouls']+=1
        if kind not in ('deliberate handball','simulation','obstruction'): self.stats[victim]['fouls_won']+=1
        if kind in ('standing','sliding','recovery','shoulder','poke','block'): self.ground_duel(marker,victim,kind,'foul')
        if kind=='aerial':
            st['aerial_duels']+=1; self.stats[victim]['aerial_duels']+=1
            self.stats[victim]['aerial_duels_won']+=1
            self.record.aerials.append(dict(minute=self.minute,winner=victim,loser=marker,context='aerial foul'))
        contact_x=self.ball_state.position[0] if i==0 else 105-self.ball_state.position[0]
        contact_y=self.ball_state.position[1]
        restart='indirect_free_kick' if kind=='obstruction' else 'penalty' if contact_x>=88.5 and abs(contact_y-34)<=20.16 else 'free_kick'
        severity=self.dice.detail.random()+.025*aggression+.025*(1-self.eff(marker,'decision')/100)-(.10+.10*q['professionalism']/20)*(booked and not meant)
        straight=severity>1.022
        caution=kind in ('tactical trip','holding','shirt pull','obstruction','deliberate handball') and self.transition==i or severity>1-.21*self.referee or (st['fouls']>=3 and self.dice.detail.random()<.12*self.referee*(.25 if booked else 1))
        incident=self.foul_type(marker,victim,severity,straight,caution) if kind in ('standing','sliding','recovery','shoulder','poke','block') else kind
        self.record.events.append([self.minute,'foul',self.sides[j],q['name'],incident,self.player(victim)['name']])
        st['foul_'+incident.replace(' ','_')]+=1
        self.stats[victim]['set_pieces_won']+=1
        self.record.counts['located_fouls']+=1
        self.award(restart,i,'physical foul')
        if straight: self.dismiss(marker,j,'serious foul play: '+incident,3)
        elif caution: self.caution_player(marker,j,incident)
        return True

    def record_physical_challenge(self,foul,advantage):
        """Use the existing physical judgement; do not roll for a foul again."""
        marker,victim=foul['player'],foul['victim']
        team=self.defending
        incident=foul.get('offence',foul['severity']+' tackle')
        self.stats[marker]['fouls']+=1
        self.stats[marker]['foul_'+incident.replace(' ','_')]+=1
        self.stats[victim]['fouls_won']+=1
        self.record.counts['located_fouls']+=1
        self.record.events.append([self.minute,'foul',self.sides[team],self.player(marker)['name'],incident,self.player(victim)['name']])
        if advantage:
            self.record.counts['physical_advantages']+=1
        else:
            self.stats[victim]['set_pieces_won']+=1
            self.holder=None
            self.reset_ball_state(foul['position'][:2],'physical_foul')
            kind,side=foul['restart']
            self.award('free_kick' if kind=='direct_free_kick' else kind,side,'physical foul')
        if foul['card']=='red': self.dismiss(marker,team,incident,3)
        elif foul['card']=='yellow': self.caution_player(marker,team,incident)

    def contest_foul(self,x,y,kind,base):
        offender,victim,t=(y,x,self.defending) if self.dice.defending.random()<.5 else (x,y,self.attacking)
        return self.challenge_foul(offender,victim,kind,1-t,t,base)

    def caution_player(self,k,t,reason):
        return discipline.caution_player(self.stats, self.player, self.record.events, self.minute, self.sides, self.line, k, t, reason)

    def dismiss(self,k,t,reason,ban=3):
        return discipline.dismiss(self.stats, self.player, self.record.events, self.minute, self.sides, self.line, k, t, reason, ban)

    def misconduct(self,k,t,reason):
        self.stats[k]['misconduct']+=1
        return self.caution_player(k,t,reason)

    def misconduct_risk(self,k):
        return discipline.misconduct_risk(self.player, self.stats, k)

    def foul_type(self,k,v,severity,straight,caution):
        return discipline.foul_type(self.has, self.dice.discipline, self.eff, self.player, k, v, severity, straight, caution)
