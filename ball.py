import math
from utils import clamp, mean

def locate(ball, team,depth,wide):
    ball[:]=[105*depth if team==0 else 105*(1-depth),34*(1+wide if team==0 else 1-wide)]

def ball_path(ball, ball_events, minute, sides, award, team, dx, dy, reason):
    # Coordinates are relative to the last touching team's attacking direction.
    # Resolve the first boundary crossed, including diagonal deflections.
    start=ball.copy()
    sign=1 if team==0 else -1
    x=start[0]/105 if team==0 else 1-start[0]/105
    y=sign*(start[1]-34)/34
    edges=[]
    if dx>0: edges.append(((1-x)/dx,'far'))
    elif dx<0: edges.append((-x/dx,'near'))
    if dy>0: edges.append(((1-y)/dy,'side'))
    elif dy<0: edges.append(((-1-y)/dy,'side'))
    hits=[(t,edge) for t,edge in edges if 0<=t<=1]
    fraction,edge=min(hits) if hits else (1,None)
    ball[:]=[clamp(start[0]+sign*105*dx*fraction,0,105),clamp(start[1]+sign*34*dy*fraction,0,68)]
    ball_events.append(dict(minute=minute,reason=reason,start=start,end=ball.copy(),last_touch=sides[team],boundary=edge))
    if edge is None: return False
    kind='throw_in' if edge=='side' else 'goal_kick' if edge=='far' else 'corner'
    award(kind,1-team,reason)
    return True

def inaccurate_path(ball, restart_rng, ball_path, team,depth,wide,reason,skill,pressure,spread):
    sign=1 if team==0 else -1
    dx=105*depth-(ball[0] if team==0 else 105-ball[0])
    dy=34*wide-sign*(ball[1]-34)
    distance=math.hypot(dx,dy)
    error=spread*(1.5-skill/100)*(1+.35*clamp(pressure,0,1))
    angle=math.atan2(dy,dx)+clamp(restart_rng.gauss(0,error),-1.2,1.2)
    length=max(.5,distance*(1+clamp(restart_rng.gauss(0,error),-.65,.85)))
    return ball_path(team,length*math.cos(angle)/105,length*math.sin(angle)/34,reason)

def deflect_path(restart_rng, ball_path, team,reason,incoming,force,angle,skill,proximity=1):
    # Equivalent travel distances, not measured velocities. Combine incoming and contact vectors.
    contact=angle+restart_rng.uniform(-math.pi,math.pi)*(1-.45*skill/100)
    retained=incoming*restart_rng.uniform(.15,.85)*(.6+.4*proximity)
    impulse=force*restart_rng.uniform(.15,1.25)
    return ball_path(team,(retained*math.cos(angle)+impulse*math.cos(contact))/105,(retained*math.sin(angle)+impulse*math.sin(contact))/34,reason)

def tackle_path(eff, deflect_path, team,kind,defender,attacker,contested=False):
    force={'sliding':24,'recovery':18,'standing':8,'poke':10,'shoulder':9,'block':14}[kind]
    return deflect_path(team,'tackle deflection',3+eff(attacker,'pace')/10,force*(.5+eff(defender,'strength')/100)*(1.4 if contested else 1),math.pi,eff(defender,'defend'))

def in_box(ball, team):
    return (ball[0] if team==0 else 105-ball[0])<=16.5 and abs(ball[1]-34)<=20.16


# SI units; coefficients are provisional until calibrated.
BALL_MASS=.43
BALL_RADIUS=.11
GRAVITY=9.81
AIR_DRAG=.018
ROLL_DECEL=.8
RESTITUTION=.55
MAGNUS=.001

def step_ball(position,velocity,spin,dt):
    x,y,z=position
    vx,vy,vz=velocity
    sx,sy,sz=spin  # radians per second
    if z<=BALL_RADIUS and vz<=0:
        z=BALL_RADIUS
        speed=math.hypot(vx,vy)
        scale=max(0,1-ROLL_DECEL*dt/speed) if speed else 0
        vx*=scale; vy*=scale; vz=0
        return (x+vx*dt,y+vy*dt,z),(vx,vy,vz)
    speed=math.sqrt(vx*vx+vy*vy+vz*vz)
    ax=-AIR_DRAG*speed*vx+MAGNUS*(sy*vz-sz*vy)
    ay=-AIR_DRAG*speed*vy+MAGNUS*(sz*vx-sx*vz)
    az=-GRAVITY-AIR_DRAG*speed*vz+MAGNUS*(sx*vy-sy*vx)
    nx=x+vx*dt+.5*ax*dt*dt
    ny=y+vy*dt+.5*ay*dt*dt
    nz=z+vz*dt+.5*az*dt*dt
    vx+=ax*dt; vy+=ay*dt; vz+=az*dt
    if nz<BALL_RADIUS:
        nz=BALL_RADIUS
        vz=-vz*RESTITUTION if vz<-.8 else 0
        vx*=.85; vy*=.85
    return (nx,ny,nz),(vx,vy,vz)
