import math
from utils import clamp, mean

def pass_geometry(ball, i, j, position, attack_width, line, role, defensive_depth, defensive_width, eff, receiver):
    x=ball[0] if i==0 else 105-ball[0]
    y=(ball[1]-34)*(1 if i==0 else -1)
    dx=105*position(receiver,i,'attack')[2]-x
    dy=34*attack_width(receiver,i)-y
    distance=math.hypot(dx,dy)
    obstruction=0
    for d in line[j]:
        if role(d)=='GK': continue
        px=105*(1-defensive_depth(d,j))-x; py=-34*defensive_width(d,j)-y
        t=(px*dx+py*dy)/(distance**2+1e-9)
        if 0<t<=1:
            obstruction=max(obstruction,math.exp(-math.hypot(px-t*dx,py-t*dy)/3)*eff(d,'defend')/100)
    return distance,dx,obstruction

def pass_probability(pass_geometry, pressure_reach, j, line, role, press, eff, difficulty, k,receiver,kind='short',geometry=None):
    distance,forward,obstruction=geometry if geometry is not None else pass_geometry(receiver)
    pressure=max((pressure_reach(d,j) for d in line[j] if role(d)!='GK'),default=0)*press[j]
    long_weight=clamp((distance-15)/25,0,1)
    delivery=(1-long_weight)*eff(k,'passing')+long_weight*eff(k,'long_passing')
    accuracy=clamp(.96+(.85*delivery+.15*eff(k,'technique')-70)/350-.0018*distance-.0025*max(0,distance-20)-.07*pressure+.4*difficulty.get(kind,0),.35,.99)
    speed=6 if kind!='chipped' else 10
    return accuracy*control_probability(eff(receiver,'first_touch'),eff(receiver,'composure'),eff(receiver,'balance'),speed,pressure)

def control_probability(first_touch,composure,balance,speed,pressure):
    difficulty=max(0,speed-6)*.012+clamp(pressure,0,1)*.08*(1-composure/100)
    return clamp(.98+(.8*first_touch+.2*balance-70)/500-difficulty,.45,.995)

def select_receiver(pass_geometry, pass_probability, direct, i, transition, eff, choose, k,options,progressive=False,wide_space=None):
    weights=[]
    for receiver in options:
        geometry=pass_geometry(receiver)
        distance,forward,_=geometry
        safety=pass_probability(k,receiver,geometry=geometry)-.12*geometry[2]
        ambition=(.4+direct[i]+.35*progressive+.3*(transition==i))
        reward=clamp(forward/35,-1,1)*ambition*(1-geometry[2])*(.5+eff(k,'vision')/100)
        reward+=(1-direct[i])*(.5+eff(k,'teamwork')/100)*math.exp(-distance/18)*2
        weights.append(math.exp((2+8*eff(k,'decision')/100)*safety+reward+(wide_space(receiver)*eff(k,'vision')/100*math.exp(-distance/35) if wide_space else 0))*(.7+.3*eff(receiver,'decision')/100))
    return choose(options,weights)

