import math
from utils import clamp, mean

def coverage(position, defensive_depth, eff, press, instructions, transition, k,z,attacking,team):
    pos,base_x,depth=position(k,team,"attack" if attacking else "defend"); side=base_x/.75
    if not attacking: depth=defensive_depth(k,team)
    mobility=(eff(k,'pace')+eff(k,'stamina'))/200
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
    return math.exp(-1.8*(x-z*.75)**2-2*(y-target)**2)

def pressure_reach(ball, defensive_width, defensive_depth, eff, k,team):
    x=ball[0]/105 if team==0 else 1-ball[0]/105
    y=(ball[1]-34)/34*(1 if team==0 else -1)
    wide=defensive_width(k,team)
    distance=math.hypot(105*(defensive_depth(k,team)-x),34*(wide-y))
    return math.exp(-distance/(12+eff(k,'pace')/5))

def step_player(x,y,vx,vy,tx,ty,pace,acceleration,agility,dt):
    top=3+7*pace/99
    accel=1+5*acceleration/99
    brake=accel*(1+agility/99)
    return step_player_si(x,y,vx,vy,tx,ty,top,accel,brake,dt)


def step_player_si(x,y,vx,vy,tx,ty,top,accel,brake,dt):
    """Move towards a target using metres, seconds and explicit physical limits.

    Braking can be stronger than acceleration; turning still costs lateral
    acceleration. A moving player must brake before reversing direction.
    """
    if not all(math.isfinite(v) for v in (x,y,vx,vy,tx,ty,top,accel,brake,dt)) or min(top,accel,brake,dt)<=0:
        raise ValueError('Invalid movement state or limits')
    dx,dy=tx-x,ty-y
    distance=math.hypot(dx,dy)
    speed=min(top,math.sqrt(2*brake*distance),distance/dt)
    ux,uy=(dx/distance*speed,dy/distance*speed) if distance else (0,0)
    dvx,dvy=ux-vx,uy-vy
    current=math.hypot(vx,vy)
    if current:
        along=(vx*dvx+vy*dvy)/current
        lateral=(vx*dvy-vy*dvx)/current
        limit=min(brake,current/dt) if along<0 else accel
        required=math.hypot(along/limit,lateral/accel)
    else:
        required=math.hypot(dvx,dvy)/accel
    fraction=min(1,dt/required) if required else 0
    nvx,nvy=vx+dvx*fraction,vy+dvy*fraction
    nx=clamp(x+(vx+nvx)*dt/2,0,105)
    ny=clamp(y+(vy+nvy)*dt/2,0,68)
    if nx==0 and nvx<0 or nx==105 and nvx>0: nvx=0.
    if ny==0 and nvy<0 or ny==68 and nvy>0: nvy=0.
    return nx,ny,nvx,nvy

