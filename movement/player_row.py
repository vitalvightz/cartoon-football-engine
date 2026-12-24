"""A player as the row of numbers its C++ takes (native/movement/player.hpp), and what a tick there changed of it."""
import ctypes
import math
import struct
from body import _gait, gait_row
from native import library
from .dive import Dive
from .jump import Jump
from .stepping import TROUBLE, _intent, _limits

NONE=math.nan
SECTIONS=dict(gait='141d',moving='17dQ',active='10d',pending='10d',jump='11d',dive='48d',command='145d',traits='22d',stance='7d',hurt='4d',swerve='11d',arm='11d',spot='3d',back='5d',wrist='4d')
_pack={name:struct.Struct(form).pack for name,form in SECTIONS.items()}
_read={name:struct.Struct(SECTIONS[name]).unpack_from for name in ('moving','jump','dive')}
_no={name:struct.pack(form,*(NONE,)*struct.calcsize(form)) if form[-1]=='Q' else struct.pack(form,*(NONE,)*int(form[:-1])) for name,form in SECTIONS.items() if form[-1]!='Q'}
_at,_end={},0       # where each of the parts a tick changes lies in the row
for _name in ('gait','moving','active','pending','jump','dive','command'): _at[_name]=slice(_end,_end+struct.calcsize(SECTIONS[_name])); _end=_at[_name].stop
_moved=slice(_at['active'].start,_end)
_one=ctypes.create_string_buffer(sum(struct.calcsize(form)*dict(arm=2,spot=4,wrist=2).get(name,1) for name,form in SECTIONS.items()))
PARTS_HURT={'head':0,'neck':0,'torso':1,'chest':2,'foot':3,'shin':4,'thigh':5,'arm':6,'hand':7}
LIMBS={'left_foot':0.,'right_foot':1.,'left_hand':2.,'right_hand':3.}
ACTIONS={'hand_save':1.,'tackle_contact':2.}        # what is more than a touch
TRAILS=('fold','along','apart')
POINTS=44           # of its limbs' sweeps, at the most
_spot=(NONE,)*3
KEPT=1024
_rows,_commands,_limit_rows,_worked={},{},{},{}     # by identity; by what they hold; what came of a row


def _remember(known,thing,row):
    """Rows are kept with what they are of, so that no other can come to have its identity."""
    if len(known)>KEPT: known.clear()
    known[id(thing)]=thing,row
    return row


def _known(known,thing,row):
    was=known.get(id(thing))
    return was[1] if was is not None and was[0] is thing else _remember(known,thing,row(thing))


def _command_row(command):
    sweeps,path=[],[]
    if hasattr(command,'zone'):         # ball.BodyControl: only its trunk or a thigh
        side,_,thigh=command.zone.partition('_'); does=3.,0.,float(side=='right') if thigh else NONE
    else:
        does=ACTIONS.get(command.action,0.),command.crouch,NONE
        for sweep in (command.sweep,command.second):
            if sweep is None: continue
            points=sweep.start,*sweep.waypoints,sweep.end; path+=(v for point in points for v in point); sweeps+=(LIMBS[sweep.zone],sweep.duration,len(points))
    if len(path)>3*POINTS: raise ValueError('Limb path has too many points')
    kind,crouch,thigh=does
    return _pack['command'](kind,command.ready_at,command.end_at,*command.lean,crouch,thigh,*sweeps,*(NONE,)*(6-len(sweeps)),*path,*(NONE,)*(3*POINTS-len(path)))


def _dive_row(dive):
    feet=[v for at,swings in dive.feet or ((_spot,None),)*2 for v in (*at,*(swings or _spot))]
    return _pack['dive'](dive.launched_at,dive.speed,*dive.direction,dive.rotation_rate,dive.landing_at,dive.recovery,dive.ground_decel,dive.fall,NONE if dive.lead is None else dive.lead=='right',
        dive.recline,TRAILS.index(dive.trail),dive.toes,dive.tuck,dive.turn,dive.alert,dive.slow,dive.bent,dive.get_up,dive.front,dive.over,dive.tips,dive.tipped,dive.curl,*feet,
        *(v for hand in dive.hands or (_spot,)*2 for v in hand),*dive.push,dive.over_rate,dive.turning,dive.tip_rate,dive.acts)


def _dive(v):
    lead=None if v[9]!=v[9] else 'right' if v[9] else 'left'
    feet=() if v[24]!=v[24] else tuple((v[n:n+3],None if v[n+3]!=v[n+3] else v[n+3:n+6]) for n in (24,30))
    return Dive(v[0],v[1],v[2:4],v[4],v[5],v[6],v[7],v[42:44],bool(v[8]),lead,v[10],TRAILS[int(v[11])],v[12],v[13],v[14],v[15],v[16],v[45],v[17],v[18],v[19],v[20],v[44],v[21],v[22],v[46],v[23],v[47],
                feet,() if v[36]!=v[36] else (v[36:39],v[39:42]))


def _made(player):
    p,none,pack=player,_no,_pack; pose,leap,hurt=p.pose,p.leap,p.hurt; free=_spot,_spot,(0.,0.,0.),(0.,0.,0.)
    row=[gait_row(p.gait) if p.gait is not None else none['gait'],
         pack['moving'](*p.state,p.facing,*(p.sway or (NONE,)*6),*p.awaited,*p.tipping,p.upset_at,p.spin,p.luck),
         pack['active'](*_intent(p.active)),none['pending'] if p.pending is None else pack['pending'](*_intent(p.pending)),
         none['jump'] if p.jump is None else pack['jump'](p.jump.launched_at,p.jump.speed,p.jump.recovery,*p.jump.push,*p.jump.given,*p.jump.lean),
         none['dive'] if p.dive is None else _dive_row(p.dive),none['command'] if p.control is None else _known(_commands,p.control,_command_row),
         pack['traits'](p.height,p.mass,NONE if p.strength is None else p.strength,NONE if p.balance is None else p.balance,p.capacity['top'] if p.capacity else NONE,p.reaction,p.judgement,p.freshness,
             p.grip,*p.turf,p.theatre,p.side_on,max((min(1.,want.push) for want in p.arms if want),default=0.),*((leap['height'],leap['agility'],leap['balance']) if leap else _spot),
             *((*p.weight[0],*p.weight[1:]) if p.weight else (NONE,)*5))]
    row.append(none['stance'] if pose is None else pack['stance'](*pose.lean,*(v for foot in pose.feet for v in foot or (NONE,NONE)),pose.low))
    if hurt: side,_,part=hurt[0].rpartition('_'); row.append(pack['hurt'](PARTS_HURT[part],NONE if not side else float(side=='right'),*hurt[1:]))
    else: row.append(none['hurt'])
    row.append(none['swerve'] if p.swerve is None else pack['swerve'](*_intent(p.swerve[0]),p.swerve[1]))
    row+=(none['arm'] if hand is None else pack['arm'](*hand.goal,hand.share,hand.bar,*((v for at in hand.folded for v in at) if hand.bar else (NONE,)*6)) for hand in p.hands)
    row+=(pack['spot'](*(aside or clear)) for aside,clear in zip(p.aside,free))
    row.append(pack['back'](*(p.bent or (0.,0.)),p.squared,*(p.gaze[:2] if p.gaze else (NONE,NONE))))
    row+=(pack['wrist'](*wrist.bend,wrist.twist,wrist.curl) for wrist in p.wrists)
    return b''.join(row)


def player_row(player):
    """The player as numbers; the same player is asked about again and again."""
    return _known(_rows,player,_made)


def limit_row(limits,capacity):
    """Shared limits, or the player's own where it has them."""
    key=(*limits.items(),None,*(capacity.items() if capacity else ())); row=_limit_rows.get(key)
    if row is None:
        if len(_limit_rows)>KEPT: _limit_rows.clear()
        row=_limit_rows[key]=struct.pack('13d',*_limits(**{**limits,**(capacity or {})}))
    return row


def asks(what,player,*numbers):
    """One number the C++ says of that player."""
    return getattr(library(),'movement_'+what)(player_row(player),*map(ctypes.c_double,numbers))


def _changes(style,row,out):
    """What is not as it was, but for what the player had already: (new fields, whether its next intent is in force, or gone, whether its action is over)."""
    x,y,vx,vy,facing,*sway,ax,ay,tx,ty,upset_at,spin,luck=_read['moving'](out,_at['moving'].start)
    fields=dict(state=(x,y,vx,vy),facing=facing,sway=None if sway[0]!=sway[0] else tuple(sway),awaited=(ax,ay),tipping=(tx,ty),upset_at=upset_at,spin=spin,luck=luck)
    def new(part): return out[_at[part]]!=row[_at[part]]
    if style and new('gait'): fields['gait']=_gait(out,style)
    if out[_moved]==row[_moved]: return fields,False,False,False
    if new('jump'):
        v=_read['jump'](out,_at['jump'].start); fields['jump']=None if v[0]!=v[0] else Jump(*v[:3],v[3:5],v[5:9],v[9:])
    if new('dive'):
        v=_read['dive'](out,_at['dive'].start); fields['dive']=None if v[0]!=v[0] else _dive(v)
    return fields,new('active'),new('pending'),new('command')


def results(what,player,key,ask,many=1):
    """The players that come of asking ``what`` of this one. What was asked before of one with a stride is not worked out
    again: every option a passer weighs plays the same players on through the same ticks. ``ask`` fills a buffer with their rows."""
    row=player_row(player); asked=player.gait is not None and (what,row,*key); known=_worked.get(asked)
    if known is None:
        size=len(row); buffer=_one if many==1 else ctypes.create_string_buffer(size*many); trouble=ask(row,buffer)
        if trouble: raise ValueError(TROUBLE[trouble])
        raw=buffer.raw; rows=[raw] if many==1 else [raw[n*size:(n+1)*size] for n in range(many)]
        known=[(out,*_changes(player.gait and player.gait.style,row,out)) for out in rows]
        if asked:
            if len(_worked)>KEPT: _worked.clear()
            _worked[asked]=known
    made=[]
    for out,fields,switched,done,over in known:
        after=object.__new__(type(player)); own=after.__dict__; own.update(player.__dict__); own.update(fields)
        if switched: own['active']=player.pending
        if done: own['pending']=None
        if over: own['control']=None
        _remember(_rows,after,out); made.append(after)
    return made
