"""Where team-mates and pressers go."""
import math
from utils import clamp

GATHERS = 3.  # m/s^2 a walker slows by to wait for the step it jumps off (estimate; walkers stop in about half a second)

def coverage(position, defensive_depth, eff, press, instructions, transition, k,z,attacking,team):
    pos,base_x,depth=position(k,team,"attack" if attacking else "defend"); side=base_x/.75
    if not attacking: depth=defensive_depth(k,team)
    mobility=(eff(k,'pace')+eff(k,'work_rate'))/200
    x=side*.75+clamp(z-side*.75,-1,1)*mobility*(.25 if attacking else .18+.22*press[team])
    y=clamp(depth+(.12 if attacking else -.12)*mobility,0,1)
    instruction=instructions[team]
    if instruction and instruction[0]==k:
        problem,zone=instruction[1:]
        if not attacking and problem!="limited_attack": x+=.20*(zone*.75-x); y+=.12*(.35-y)
        if attacking and problem=="limited_attack": y=min(1,y+.08)
    if not attacking:
        x*=.92; y+=.10*(.35-y)
        if transition==team: y+=.06*mobility
    elif transition==team:
        y=min(1,y+.08*mobility)
    target=.75 if attacking else .35
    return math.exp(-1.8*(x-z*.75)**2-2*(y-target)**2)*(.8+.2*eff(k,'off_the_ball' if attacking else 'positioning')/100)

def support_targets(ball, teammates, opponents, offside, intelligence, supporters=3):
    """Coordinated support from live space, in team-relative metres (x attacks, y from centre).

    Candidate points ring the ball; each offers an open lane, free space and a gain
    in positional threat (xT). Football intelligence decides how much a player
    weighs that opportunity against the run it costs. Greedy assignment keeps
    supporters apart, so the shape emerges from space instead of fixed slots.
    """
    from passing import pitch_value
    def lane(target):
        x,y=target[0]-ball[0],target[1]-ball[1]
        length=x*x+y*y
        clearance=5.
        for px,py in opponents:
            t=clamp(((px-ball[0])*x+(py-ball[1])*y)/length,0,1)
            clearance=min(clearance,math.hypot(px-ball[0]-t*x,py-ball[1]-t*y))
        return clearance
    here=pitch_value((ball[0],34+ball[1]),0)
    opportunities=[]
    for radius in (7.,13.,20.):
        for step in range(12):
            angle=step*math.pi/6
            target=(min(clamp(ball[0]+radius*math.cos(angle),3.15,101.85),offside),clamp(ball[1]+radius*math.sin(angle),-32.3,32.3))
            if math.dist(target,ball)<1: continue
            space=min((math.dist(target,o) for o in opponents),default=10.)
            gain=pitch_value((target[0],34+target[1]),0)-here
            opportunities.append((target,lane(target),min(space,10.),gain))
    if not opportunities: return {}
    scale=max(abs(o[3]) for o in opportunities) or 1.
    targets={}
    while len(targets)<min(supporters,len(teammates)):
        best=None
        for k,position in teammates.items():
            if k in targets: continue
            for target,clearance,space,gain in opportunities:
                spacing=min((math.dist(target,v) for v in targets.values()),default=10.)
                if spacing<6: continue
                # Opportunity in [0,3]: open lane, free space, threat gain relative to the options.
                value=clearance/5+space/10+gain/scale
                score=intelligence[k]*value-math.dist(position,target)/10
                if best is None or score>best[0]: best=(score,k,target)
        if best is None: break
        targets[best[1]]=best[2]
    return targets


def pressure_reach(ball, defensive_width, defensive_depth, eff, k,team):
    x=ball[0]/105 if team==0 else 1-ball[0]/105
    y=(ball[1]-34)/34*(1 if team==0 else -1)
    wide=defensive_width(k,team)
    distance=math.hypot(105*(defensive_depth(k,team)-x),34*(wide-y))
    return math.exp(-distance/(12+(.5*eff(k,'pace')+.5*eff(k,'acceleration'))/5))
