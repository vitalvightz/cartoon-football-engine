"""Getting to the ball: receiving, pursuing."""
import ctypes
import math
from ball import BALL_RADIUS, DEFAULT_SURFACE, PHYSICS_DT
from ball.motion import SEGMENT, _row
from movement.player_row import ACTIONS, LIMBS, _command, limit_row, player_row, results
from native import library
from . import settings
from .play import Scene

# A foot receives a rolling ball this far above its middle (m; Liu 2025, 7.1 cm
# for advanced players), or the ball's own spin climbs it. It draws back over
# this much ground (stature; estimated).
TOUCH_ABOVE,TOUCH_GIVE=.07,.11
_double=ctypes.c_double


def foot_out_and_back(key,player,zone,out,home,ready,step,speed,action):
    """Plan a foot that goes out, waits, then draws back."""
    if zone not in ('left_foot','right_foot') or action not in ('foot_control','ground_receive','dribble_touch','sole_control','kick','tackle_contact'):
        return None
    three=_double*3
    command=(_double*148)()
    library().physics_foot_out_and_back(player_row(player),int(LIMBS[zone]),three(*out),three(*home),*map(_double,(ready,step,speed)),
                                       ACTIONS.index(action),command)
    return _command(tuple(command)) if math.isfinite(command[0]) else None


def plan_receiving_control(ball,player,key,*,limits,time_origin,reaction_delay,miss=(0.,0.,0.,0.),surface=DEFAULT_SURFACE):
    """Meet a ball with a foot, thigh or chest that gives way as it arrives."""
    if player.dive and time_origin+ball.elapsed<player.dive.ready_at: return player
    scene=Scene(ball,{key:player},limits,time_origin,surface)
    scene.ask('receive',_double(reaction_delay),(_double*4)(*miss))
    return scene.planned()[key]


plan_foot_control=plan_receiving_control


def earliest_reach(ball,path,key,player,delay,*,limits,time_origin,max_ticks=1920,jump_speed=None,face_launch=False,prune=False,bounded=False):
    """Closest legal-zone approach to the forecast ball path: gap, time, cue."""
    initial,final,data=(path.initial,path.final,path.rows) if path is not None else (ball,ball,b'')
    limits=limit_row(limits,player.capacity)
    connected=settings.CONNECTED_LEG_GEOMETRY
    score=(_double*2)()
    # Results also return the scores, so every question is read as one native call.
    def ask(row,out):
        return library().physics_earliest_reach(
            _row(ball),_row(initial),_row(final),data,len(data)//SEGMENT.size,path is not None,row,
            *map(_double,(delay,time_origin,PHYSICS_DT)),max_ticks,limits,_double(math.nan if jump_speed is None else jump_speed),
            face_launch,prune,bounded,connected,score,out)
    result=results('earliest_reach',player,None,ask)[0]
    return *score,result


def _pursuit(ball,players,candidates,limits,time_origin,max_ticks,surface,jump_speeds,teams,receiver,shape_targets,previous_touch,run):
    moving=any(ball.velocity) or ball.position[2]>BALL_RADIUS or any(ball.spin[:2])
    if moving and (type(max_ticks) is not int or max_ticks<0): raise ValueError('Prediction steps must be a non-negative integer')
    scene=Scene(ball,players,limits,time_origin,surface,exclude=() if previous_touch is None else (previous_touch,))
    order={key:i for i,key in enumerate(candidates)}
    indices={key:i for i,key in enumerate(scene.keys)}
    for key in candidates:
        if key not in indices: raise KeyError(key)
    team_ids={team:i for i,team in enumerate(dict.fromkeys(teams.values()))} if teams is not None else {}
    row=_double*10
    missing=math.nan
    speed=jump_speeds or {}
    shape=shape_targets or {}
    rows=(row*len(players))(*(row(
        delay,*miss,speed.get(key) if speed.get(key) is not None else missing,
        team_ids[teams[key]] if teams is not None and key in order else missing,
        order.get(key,missing),*shape.get(key,(missing,missing)))
        for key in scene.keys for delay,miss in (candidates.get(key,(0.,(0.,)*4)),)))
    if teams is not None:
        rank={key:i for i,key in enumerate(sorted(candidates))}
    else:
        rank={}
    scene.ask('pursue',rows,(_double*len(players))(*(rank.get(key,0) for key in scene.keys)),
              max_ticks,teams is not None,indices[receiver] if receiver in order else -1,run)
    return scene


def plan_pursuit(ball,players,candidates,*,limits,time_origin,max_ticks=1920,surface=DEFAULT_SURFACE,jump_speeds=None,teams=None,receiver=None,shape_targets=None):
    """Give nominated players a delayed cue to a forecast intercept point."""
    return _pursuit(ball,players,candidates,limits,time_origin,max_ticks,surface,jump_speeds,teams,receiver,shape_targets,None,False).planned()


def pursue_loose_ball(ball,players,candidates,*,limits,time_origin,max_ticks=1920,surface=DEFAULT_SURFACE,jump_speeds=None,teams=None,previous_touch=None,shape_targets=None):
    """Plan pursuit and run the shared clock until a touch, exit or horizon."""
    scene=_pursuit(ball,players,candidates,limits,time_origin,max_ticks,surface,jump_speeds,teams,None,shape_targets,previous_touch,True)
    state,after,happened=scene.came()
    events=happened.many()
    return state,after,events[0] if events else None
