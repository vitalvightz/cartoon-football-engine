import math
import ball as ball_logic
from utils import clamp, mean
from tactics import MANAGERS, formation_slots, player_fit
from ratings import match_rating
from collections import Counter

def pressure_order(line, pressure_reach, eff, candidates,team):
    return sorted((k for k in candidates if k in line[team]),key=lambda k:pressure_reach(k,team)*(.5+eff(k,'decision')/200)*(.5+eff(k,'defend')/200),reverse=True)

def intervention(stats, defensive_events, minute, k,kind,outcome):
    stats[k][kind]+=1
    defensive_events.append(dict(minute=minute,player=k,technique=kind,outcome=outcome))

def recover_deflection(position, i, defensive_depth, ball, attack_width, defensive_width, eff, coordinated, j, line, defense_rng):
    def reach(k,team):
        depth=position(k,team,"attack")[2] if team==i else defensive_depth(k,team)
        x=ball[0]/105 if team==0 else 1-ball[0]/105
        y=(ball[1]-34)/34*(1 if team==0 else -1)
        return math.exp(-12*(depth-x)**2-3*((attack_width(k,team) if team==i else defensive_width(k,team))-y)**2)*eff(k,'decision')
    coordinated['second_ball_contests']+=1
    return max((i,j),key=lambda team:max((reach(k,team) for k in line[team]),default=0)*defense_rng.uniform(.7,1.3))

def read_pass(line, j, role, ball, i, position, attack_width, defensive_depth, defensive_width, eff, defense_rng, locate, press, intervention, deflect_path, recover_deflection, candidates,receiver,kind,passer,trajectory=None):
    if kind=='chipped': return None
    active=[k for k in candidates if k in line[j] and role(k)!='GK']
    if not active: return None
    x=ball[0]/105 if i==0 else 1-ball[0]/105
    y=(ball[1]-34)/34*(1 if i==0 else -1)
    dx=position(receiver,i,"attack")[2]-x
    dy=attack_width(receiver,i)-y
    ax,ay=105*dx,34*dy
    length=math.hypot(ax,ay)
    if length<.1: return None
    desired=clamp(4+length*.08,4,8)
    speed=math.sqrt(desired**2+2*ball_logic.ROLL_DECEL*length)
    pos=(0,0,ball_logic.BALL_RADIUS)
    vel=(speed*ax/length,speed*ay/length,0)
    if trajectory is None:
        trajectory=[]
        elapsed=0
        while math.hypot(*pos[:2])<length and math.hypot(*vel)>.01 and elapsed<30:
            pos,vel=ball_logic.step_ball(pos,vel,(0,0,0),.1,elapsed)
            elapsed+=.1
            trajectory.append((elapsed,pos))
    def reach(k):
        px=1-defensive_depth(k,j)-x; py=-defensive_width(k,j)-y
        px,py=105*px,34*py
        reaction=.2+.5*(1-eff(k,'anticipation')/100)
        acceleration=1+5*eff(k,'acceleration')/99
        top_speed=3+7*eff(k,'pace')/99
        def gap(sample):
            elapsed,pos=sample
            available=max(0,elapsed-reaction)
            ramp=top_speed/acceleration
            travel=.5*acceleration*min(available,ramp)**2+top_speed*max(0,available-ramp)
            return math.hypot(px-pos[0],py-pos[1])-travel-.8 if pos[2]<=1.5 else math.inf
        return float(any(gap(sample)<=0 for sample in trajectory))
    k=max(active,key=lambda k:reach(k)*(eff(k,'anticipation')+eff(k,'defend')))
    chance=.035*reach(k)*(eff(k,'anticipation')+eff(k,'defend'))/150*(.5+.5*eff(k,'concentration')/100)*(1+.35*(kind in ('forward','through_ball','cutback')))*(1.5-eff(passer,'passing')/150)
    if defense_rng.random()<chance:
        locate(j,defensive_depth(k,j),defensive_width(k,j))
        control=clamp((eff(k,'first_touch')+eff(k,'passing'))/200-.12*press[i]-.12*(kind in ('forward','through_ball','cutback')),.25,.95)
        if defense_rng.random()<control:
            intervention(k,'interceptions','possession won')
            return j
        intervention(k,'interceptions','deflected')
        if deflect_path(j,'interception deflection',math.hypot(105*dx,34*dy)*.8,12,math.atan2(-34*dy,-105*dx),eff(k,'defend'),reach(k)): return j
        return recover_deflection()

def goal_line_deflection(locate, j, restart_rng, deflect_path, eff, recover_deflection, marker):
    locate(j,.005,restart_rng.uniform(-.108,.108))
    if deflect_path(j,'goal line block',30,30,math.pi,eff(marker,'defend')): return j
    return recover_deflection()

