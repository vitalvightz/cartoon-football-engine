"""Managers: tactics, formations, substitutions, pressing."""
import discipline
import math
import squads
from ratings import match_rating
from tactics import ENABLE_INSTRUCTIONS, FORMATIONS, MANAGERS, TACTICS, diagnose, player_fit, protect_result
from utils import clamp, mean


class Management:
    def substitute(self,i,k,forced=False):
        return squads.substitute(self.used, self.minute, self.windows, self.p, self.sides, self.benches, self.score, self.detail, self.stats, self.instructions, self.line, self.entered, self.variation, self.r, self.events, i, k, forced)

    def manage_teams(self):
        """Each manager: time wasting, instructions, diagnosis and changes of formation."""
        for t in (0,1):
            desire=protect_result(self.minute,self.score[t]-self.score[1-t],self.strength[1-t]-self.strength[t],self.ranks[self.sides[t]]-self.ranks[self.sides[1-t]],self.points[self.sides[1-t]]-self.points[self.sides[t]],self.s['day'])
            if self.line[t] and self.waste_rng.random()<.14*desire:
                k=self.waste_rng.choices(self.line[t],weights=[(4 if self.p(k)['pos'] in ('GK','LB','RB') else 1)*discipline.temptation(self.p(k),'time wasting',judgement=self.eff(k,'decision')/100,composure=self.eff(k,'composure')/100,booked=bool(self.stats[k]['yellow'])) for k in self.line[t]])[0]
                reason=self.waste_rng.choice(['delaying restart','kicking ball away','carrying ball away','delaying throw-in']+(['delaying goal kick']*3 if self.p(k)['pos']=='GK' else []))
                self.stats[k]['time_wasting_attempts']+=1
                if self.waste_rng.random()<.2*self.referee:
                    self.misconduct(k,t,reason)
                else:
                    self.events.append([self.minute,'time_wasting',self.sides[t],self.p(k)['name'],reason])
            if self.instructions[t] and (self.instructions[t][0] not in self.line[t]): self.instructions[t]=None
            if self.instructions[t] and self.minute-self.instruction_start[t]==15:
                _,problem,self.zone=self.instructions[t]; start=self.instruction_start[t]
                def evidence(lo,hi):
                    if problem=='limited_attack': return sum(q for m,z,q in self.recent[t] if lo<=m<hi)
                    if problem=='central_control': return -sum(z==0 for m,z in self.turnovers[t] if lo<=m<hi)
                    return -sum(q for m,z,q in self.recent[1-t] if lo<=m<hi and -z==self.zone)
                before=evidence(start-15,start); after=evidence(start,self.minute)
                self.events.append([self.minute,'instruction_review',self.sides[t],problem,round(before,3),round(after,3)])
                if after<before: self.instructions[t]=None
            if self.minute in (46,61,76) and self.minute-self.last_change[t]>=25 and len(self.line[t])==11:
                problem,self.zone=diagnose(self.recent[t],self.recent[1-t],self.minute,self.score[t]-self.score[1-t],self.turnovers[t])
                if problem and sum(e[1]=='formation' and e[2]==self.sides[t] for e in self.events)<2:
                    tactical,judgement,adaptability,risk,decisiveness=MANAGERS[self.sides[t]]
                    # Evaluate each candidate once, using the diagnosed area rather than the score alone.
                    def merit(name):
                        a=self.assign(self.line[t],name); fit=mean([player_fit(self.P[k],v[0]) for k,v in a.items()])
                        if problem=='exposed_zone':
                            support=sum(math.exp(-2*(v[1]-self.zone*.75)**2-5*(v[2]-.35)**2) for v in a.values())
                            return fit+.055*support
                        if problem=='central_control':
                            return fit+.045*sum(math.exp(-3*v[1]**2-8*(v[2]-.55)**2) for v in a.values())
                        return fit+.045*sum(v[2]>.7 for v in a.values())
                    merits={name:merit(name) for name in FORMATIONS}
                    candidate=max(merits,key=merits.get)
                    gain=merits[candidate]-merits[self.shapes[t]]
                    self.events.append([self.minute,'diagnosis',self.sides[t],problem,self.zone,round(gain,3)])
                    if self.instructions[t] is None and ENABLE_INSTRUCTIONS:
                        roles=('CM','DM','LM','RM','LB','RB') if problem!='limited_attack' else ('AM','CM','LW','RW')
                        self.options=[k for k in self.line[t] if self.role(k) in roles]
                        if self.options:
                            k=max(self.options,key=lambda k:(self.lane(k)==self.zone,self.eff(k,'decision')))
                            self.instructions[t]=(k,problem,self.zone); self.instruction_start[t]=self.minute; self.last_change[t]=self.minute
                            self.events.append([self.minute,'instruction',self.sides[t],self.P[k]['name'],problem,self.zone])
                            continue
                    if candidate!=self.shapes[t] and gain>.025+(20-tactical)*.002 and self.detail.random()<judgement/20:
                        self.events.append([self.minute,'formation',self.sides[t],self.shapes[t],candidate]); self.shapes[t]=candidate; self.last_change[t]=self.minute; self.shape_keys[t]=None
            if self.shape_keys[t]!=(tuple(self.line[t]),self.shapes[t]):
                self.assignments[t]=self.assign(self.line[t],self.shapes[t]); self.refresh(t); self.shape_keys[t]=(tuple(self.line[t]),self.shapes[t])

    def make_substitutions(self):
        """Planned changes, from the second half on."""
        if self.minute==46 or 50<=self.minute<=88:
            for self.i in (0,1):
                if self.used[self.i]>= (2 if self.minute<65 else 3 if self.minute<75 else 5): continue
                if self.minute!=46 and (self.windows[self.i] and self.minute-max(self.windows[self.i])<8 or self.detail.random()>.32): continue
                candidates=sorted((k for k in self.line[self.i] if self.p(k)['pos']!='GK' and self.stats[k]['minutes']>=15),key=lambda k:self.p(k)['fitness']+8*(match_rating(self.stats[k],self.p(k)['pos'],self.score[self.i],self.score[1-self.i])-6.5)-5*bool(self.stats[k]['yellow']))
                for k in candidates:
                    if self.substitute(self.i,k):
                        if self.minute<60 or self.used[self.i]>=5: break
                        # At most two planned changes per window.
                        if sum(e[0]==self.minute and e[1]=='substitution' and e[2]==self.sides[self.i] for e in self.events)>=2: break

    def adjust_pressing(self):
        """Press harder when behind, less when ahead."""
        if self.minute in (30,60,75):
            for z in (0,1):
                if self.aerial_losses[z]>=3: self.direct[z]=max(.15,self.direct[z]-.15)
                self.press[z]=clamp(TACTICS[self.sides[z]][1]+(.12 if self.score[z]<self.score[1-z] else -.10 if self.score[z]>self.score[1-z] else 0),.15,.9)

    def tire_players(self):
        """A minute played: sweat and fitness."""
        for self.i,keys in enumerate(self.line):
            for k in keys:
                self.stats[k]['minutes']+=1; q=self.p(k); self.sweat(k,.20+.16*self.press[self.i]); q['fitness']=max(35,q['fitness']-(.20+.16*self.press[self.i])*(1.35-q['stamina']/150)*(.90 if self.has(k,'tireless') else 1.08 if self.has(k,'press') else 1))
