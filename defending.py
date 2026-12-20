import math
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

def read_pass(line, j, role, ball, i, position, attack_width, defensive_depth, defensive_width, eff, defense_rng, locate, press, intervention, deflect_path, recover_deflection, candidates,receiver,kind,passer):
    if kind=='chipped': return None
    active=[k for k in candidates if k in line[j] and role(k)!='GK']
    if not active: return None
    x=ball[0]/105 if i==0 else 1-ball[0]/105
    y=(ball[1]-34)/34*(1 if i==0 else -1)
    dx=position(receiver,i,"attack")[2]-x
    dy=attack_width(receiver,i)-y
    def reach(k):
        px=1-defensive_depth(k,j)-x; py=-defensive_width(k,j)-y
        t=clamp((105**2*px*dx+34**2*py*dy)/(105**2*dx*dx+34**2*dy*dy+1e-9),0,1)
        distance=math.hypot(105*(px-t*dx),34*(py-t*dy))
        time=max(0,t*math.hypot(105*dx,34*dy)/15-(.15+.25*(1-eff(k,'decision')/100)))
        speed=3+7*eff(k,'pace')/99
        acceleration=2+4*eff(k,'acceleration')/99
        ramp=min(time,speed/acceleration)
        reachable=.8+.5*acceleration*ramp*ramp+speed*(time-ramp)
        return math.exp(-max(0,distance-reachable)**2)
    k=max(active,key=lambda k:reach(k)*(eff(k,'decision')+eff(k,'defend')))
    chance=.035*reach(k)*(eff(k,'decision')+eff(k,'defend'))/150*(1+.35*(kind in ('forward','through_ball','cutback')))*(1.5-eff(passer,'passing')/150)
    if defense_rng.random()<chance:
        locate(j,defensive_depth(k,j),defensive_width(k,j))
        control=clamp((eff(k,'decision')+eff(k,'passing'))/200-.12*press[i]-.12*(kind in ('forward','through_ball','cutback')),.25,.95)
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



def pass_contact_intent(before, at_contact, event):
    """Return an interception intent only when the active movement cue targets the contact corridor.

    The contact itself is not evidence of intent. The target must be a forward,
    aligned continuation of the defender's already-active movement command.
    A cue that is still pending at contact is not treated as active.
    """
    if event is None or event.get('kind') != 'player_contact':
        return None
    if before is None or at_contact is None:
        return None
    active = getattr(at_contact, 'active', None)
    target = getattr(active, 'target', None)
    origin = getattr(before, 'position', None)
    point = event.get('position')
    if target is None or origin is None or point is None or len(point) < 2:
        return None
    ix, iy = target[0]-origin[0], target[1]-origin[1]
    cx, cy = point[0]-origin[0], point[1]-origin[1]
    intent_distance = math.hypot(ix, iy)
    contact_distance = math.hypot(cx, cy)
    if min(intent_distance, contact_distance) <= .05:
        return None
    alignment = (ix*cx+iy*cy)/(intent_distance*contact_distance)
    lateral_error = abs(ix*cy-iy*cx)/intent_distance
    if alignment < math.cos(math.radians(45)) or lateral_error > 1.5:
        return None
    return 'intercept'


def classify_pass_contact(event, opponents, *, intent=None, controlled=False):
    """Opta-aligned classification; contact alone establishes neither intent nor control."""
    if event is None or event['kind']!='player_contact':
        return None
    if event['player'] not in opponents:
        return 'reception' if controlled else 'touch'
    if intent=='intercept':
        return 'interceptions'
    if intent=='block':
        return 'blocked_passes'
    return 'touch'
