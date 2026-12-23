"""Managers: tactics, formations, substitutions, pressing."""
import discipline
import math
import squads
from ratings import match_rating
from tactics import ENABLE_INSTRUCTIONS, FORMATIONS, MANAGERS, TACTICS, diagnose, player_fit, protect_result
from utils import clamp, mean


class Management:
    def substitute(self,i,k,forced=False):
        return squads.substitute(self.used, self.minute, self.windows, self.player, self.sides, self.benches, self.score, self.dice.detail, self.stats, self.instructions, self.line, self.entered, self.variation, self.dice.match, self.record.events, i, k, forced)

    def manage_teams(self):
        """Each manager: time wasting, instructions, diagnosis and changes of formation."""
        for t in (0,1):
            desire=protect_result(self.minute,self.score[t]-self.score[1-t],self.strength[1-t]-self.strength[t],self.ranks[self.sides[t]]-self.ranks[self.sides[1-t]],self.points[self.sides[1-t]]-self.points[self.sides[t]],self.season['day'])
            if self.line[t] and self.dice.time_wasting.random()<.14*desire:
                k=self.dice.time_wasting.choices(self.line[t],weights=[(4 if self.player(k)['pos'] in ('GK','LB','RB') else 1)*discipline.temptation(self.player(k),'time wasting',judgement=self.eff(k,'decision')/100,composure=self.eff(k,'composure')/100,booked=bool(self.stats[k]['yellow'])) for k in self.line[t]])[0]
                reason=self.dice.time_wasting.choice(['delaying restart','kicking ball away','carrying ball away','delaying throw-in']+(['delaying goal kick']*3 if self.player(k)['pos']=='GK' else []))
                self.stats[k]['time_wasting_attempts']+=1
                if self.dice.time_wasting.random()<.2*self.referee:
                    self.misconduct(k,t,reason)
                else:
                    self.record.events.append([self.minute,'time_wasting',self.sides[t],self.player(k)['name'],reason])
            if self.instructions[t] and (self.instructions[t][0] not in self.line[t]): self.instructions[t]=None
            if self.instructions[t] and self.minute-self.instruction_start[t]==15:
                _,problem,zone=self.instructions[t]; start=self.instruction_start[t]
                def evidence(lo,hi):
                    if problem=='limited_attack': return sum(q for m,z,q in self.record.recent_shots[t] if lo<=m<hi)
                    if problem=='central_control': return -sum(z==0 for m,z in self.record.turnovers[t] if lo<=m<hi)
                    return -sum(q for m,z,q in self.record.recent_shots[1-t] if lo<=m<hi and -z==zone)
                before=evidence(start-15,start); after=evidence(start,self.minute)
                self.record.events.append([self.minute,'instruction_review',self.sides[t],problem,round(before,3),round(after,3)])
                if after<before: self.instructions[t]=None
            if self.minute in (46,61,76) and self.minute-self.last_change[t]>=25 and len(self.line[t])==11:
                problem,zone=diagnose(self.record.recent_shots[t],self.record.recent_shots[1-t],self.minute,self.score[t]-self.score[1-t],self.record.turnovers[t])
                if problem and sum(e[1]=='formation' and e[2]==self.sides[t] for e in self.record.events)<2:
                    tactical,judgement,adaptability,risk,decisiveness=MANAGERS[self.sides[t]]
                    # Evaluate each candidate once, using the diagnosed area rather than the score alone.
                    def merit(name):
                        a=self.assign(self.line[t],name); fit=mean([player_fit(self.players[k],v[0]) for k,v in a.items()])
                        if problem=='exposed_zone':
                            support=sum(math.exp(-2*(v[1]-zone*.75)**2-5*(v[2]-.35)**2) for v in a.values())
                            return fit+.055*support
                        if problem=='central_control':
                            return fit+.045*sum(math.exp(-3*v[1]**2-8*(v[2]-.55)**2) for v in a.values())
                        return fit+.045*sum(v[2]>.7 for v in a.values())
                    merits={name:merit(name) for name in FORMATIONS}
                    candidate=max(merits,key=merits.get)
                    gain=merits[candidate]-merits[self.shapes[t]]
                    self.record.events.append([self.minute,'diagnosis',self.sides[t],problem,zone,round(gain,3)])
                    if self.instructions[t] is None and ENABLE_INSTRUCTIONS:
                        roles=('CM','DM','LM','RM','LB','RB') if problem!='limited_attack' else ('AM','CM','LW','RW')
                        options=[k for k in self.line[t] if self.role(k) in roles]
                        if options:
                            k=max(options,key=lambda k:(self.lane(k)==zone,self.eff(k,'decision')))
                            self.instructions[t]=(k,problem,zone); self.instruction_start[t]=self.minute; self.last_change[t]=self.minute
                            self.record.events.append([self.minute,'instruction',self.sides[t],self.players[k]['name'],problem,zone])
                            continue
                    if candidate!=self.shapes[t] and gain>.025+(20-tactical)*.002 and self.dice.detail.random()<judgement/20:
                        self.record.events.append([self.minute,'formation',self.sides[t],self.shapes[t],candidate]); self.shapes[t]=candidate; self.last_change[t]=self.minute; self.shape_keys[t]=None
            if self.shape_keys[t]!=(tuple(self.line[t]),self.shapes[t]):
                self.assignments[t]=self.assign(self.line[t],self.shapes[t]); self.refresh(t); self.shape_keys[t]=(tuple(self.line[t]),self.shapes[t])

    def make_substitutions(self):
        """Planned changes, from the second half on."""
        if self.minute==46 or 50<=self.minute<=88:
            for i in (0,1):
                if self.used[i]>= (2 if self.minute<65 else 3 if self.minute<75 else 5): continue
                if self.minute!=46 and (self.windows[i] and self.minute-max(self.windows[i])<8 or self.dice.detail.random()>.32): continue
                candidates=sorted((k for k in self.line[i] if self.player(k)['pos']!='GK' and self.stats[k]['minutes']>=15),key=lambda k:self.player(k)['fitness']+8*(match_rating(self.stats[k],self.player(k)['pos'],self.score[i],self.score[1-i])-6.5)-5*bool(self.stats[k]['yellow']))
                for k in candidates:
                    if self.substitute(i,k):
                        if self.minute<60 or self.used[i]>=5: break
                        # At most two planned changes per window.
                        if sum(e[0]==self.minute and e[1]=='substitution' and e[2]==self.sides[i] for e in self.record.events)>=2: break

    def adjust_pressing(self):
        """Press harder when behind, less when ahead."""
        if self.minute in (30,60,75):
            for z in (0,1):
                if self.aerial_losses[z]>=3: self.direct[z]=max(.15,self.direct[z]-.15)
                self.press[z]=clamp(TACTICS[self.sides[z]][1]+(.12 if self.score[z]<self.score[1-z] else -.10 if self.score[z]>self.score[1-z] else 0),.15,.9)

    def tire_players(self):
        """A minute played: sweat and fitness."""
        for i,keys in enumerate(self.line):
            for k in keys:
                self.stats[k]['minutes']+=1; q=self.player(k); self.sweat(k,.20+.16*self.press[i]); q['fitness']=max(35,q['fitness']-(.20+.16*self.press[i])*(1.35-q['stamina']/150)*(.90 if self.has(k,'tireless') else 1.08 if self.has(k,'press') else 1))
