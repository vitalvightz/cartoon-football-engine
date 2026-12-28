"""A player as the row of numbers its C++ takes (native/movement/player.hpp), and what came of it there."""
import ctypes
import math
import struct
from body import _gait, gait_row
from native import library
from utils import replace
from .dive import Dive
from .jump import Jump
from .hands import Hand, Swung, Wrist
from .stepping import TROUBLE, PlayerIntent, _intent, _limits

NONE=math.nan
KNOWN=24            # how many others it can have in mind
SECTIONS=dict(gait='141d',moving='17dQ',active='11d',pending='11d',jump='11d',dive='48d',command='148d',traits='19d',stance='7d',wants='6d',
              side_on='1d',weight='5d',hurt='4d',swerve='12d',hands='44d',swung='22d',aside='6d',back='7d',wrists='42d',aware=f'{3*KNOWN}d')
_pack={name:struct.Struct(form).pack for name,form in SECTIONS.items()}
_read={name:struct.Struct(form).unpack_from for name,form in SECTIONS.items()}
_no={name:struct.pack(form,*(NONE,)*int(form[:-1])) for name,form in SECTIONS.items() if form[-1]!='Q'}
_at,_end={},0       # where each section lies in the row
for _name,_form in SECTIONS.items(): _at[_name]=slice(_end,_end+struct.calcsize(_form)); _end=_at[_name].stop
_does=slice(_at['active'].start,_at['command'].stop)      # what a tick of its own may change besides its gait and how it moves
_met=slice(_at['side_on'].start,_end)                     # and what only meeting others does
_one=ctypes.create_string_buffer(_end)
ZONES=('neck','head','torso','chest','foot','shin','thigh','arm','hand')
_numbers,_keys={},[]        # what C++ calls each key of a player
LIMBS={'left_foot':0.,'right_foot':1.,'left_hand':2.,'right_hand':3.}
DOES={'hand_save':1.,'tackle_contact':2.}        # what is more than a touch
ACTIONS=('kick','foot_control','sole_control','ground_receive','shin_block','thigh_control','dribble_touch','tackle_contact','header','braced_header','hand_save','arm_block','chest_control','chest_block','body_block')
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


def number(key):
    known=_numbers.get(key)
    if known is None: known=_numbers[key]=float(len(_keys)); _keys.append(key)
    return known


def _command_row(command):
    sweeps,path=[],[]
    if hasattr(command,'zone'):         # ball.BodyControl: only its trunk or a thigh
        side,part=_side(command.zone); does=3.,0.,side; how=float(ZONES.index(part)),command.quality,NONE
    else:
        does=DOES.get(command.action,0.),command.crouch,NONE; how=float(ACTIONS.index(command.action)),command.quality,command.sweep.max_speed
        for sweep in (command.sweep,command.second):
            if sweep is None: continue
            points=sweep.start,*sweep.waypoints,sweep.end; path+=(v for point in points for v in point); sweeps+=(LIMBS[sweep.zone],sweep.duration,len(points))
    if len(path)>3*POINTS: raise ValueError('Limb path has too many points')
    kind,crouch,thigh=does
    return _pack['command'](kind,command.ready_at,command.end_at,*command.lean,crouch,thigh,*sweeps,*(NONE,)*(6-len(sweeps)),*how,*path,*(NONE,)*(3*POINTS-len(path)))


def _command(v):
    from ball import BodyControl, FootControl, LimbSweep        # (they are made with what is in this package)
    kind,ready_at,_,*lean,crouch,thigh=v[:7]; action,quality,most=v[13:16]; at=16
    if kind==3.: return BodyControl(('' if thigh!=thigh else 'right_' if thigh else 'left_')+ZONES[int(action)],ready_at,v[2]-ready_at,quality,tuple(lean))
    sweeps=[]
    for limb,lasts,points in (v[7:10],v[10:13]):
        if limb!=limb: sweeps.append(None); continue
        points=[v[n:n+3] for n in range(at,at+3*int(points),3)]; at+=3*len(points)
        sweeps.append(LimbSweep(('left_foot','right_foot','left_hand','right_hand')[int(limb)],points[0],points[-1],lasts,most,tuple(points[1:-1])))
    return FootControl(sweeps[0],ready_at,quality,ACTIONS[int(action)],sweeps[1],tuple(lean),crouch)


def _intended(v):
    x,y,facing,ready_at,observed_at,expected_at,*arrival,to,by,yields=v
    return PlayerIntent((x,y),facing,observed_at,ready_at-observed_at,None if expected_at!=expected_at else expected_at,None if arrival[0]!=arrival[0] else tuple(arrival),None if to!=to else (to,by),bool(yields))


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


def _side(name):
    """(which side, the part's own name) of a part of the body."""
    side,_,part=name.rpartition('_')
    return NONE if not side else float(side=='right'),part


def _hand_row(hand):
    if hand is None: return (NONE,)*22
    return (*hand.goal,hand.share,hand.bar,*((v for at in hand.folded for v in at) if hand.folded else (NONE,)*6),number(hand.player),hand.zone,hand.rate,*(hand.held or _spot),
            hand.force,NONE if hand.since is None else hand.since,hand.pushed,hand.pulled,hand.bar_rate)


def _hand(v):
    if v[11]!=v[11]: return None
    made=object.__new__(Hand); made.__dict__.update(player=_keys[int(v[11])],zone=int(v[12]),goal=v[:3],share=v[3],rate=v[13],held=None if v[14]!=v[14] else v[14:17],force=v[17],since=None if v[18]!=v[18] else v[18],
                                                    pushed=v[19],pulled=v[20],bar=v[4],bar_rate=v[21],folded=None if v[5]!=v[5] else (v[5:8],v[8:11]))
    return made


def _swung(v):
    if v[3]!=v[3]: return None
    made=object.__new__(Swung); made.__dict__.update(turn=v[:3],bend=v[3],turning=v[4:7],bending=v[7],went=v[8:])
    return made


def _wrist_row(wrist): return (*wrist.bend,wrist.twist,wrist.curl,wrist.spread,wrist.tense,*(wrist.way or _spot),*wrist.rate,*(wrist.rest or _spot),*(wrist.at or _spot),*wrist.goes)


def _wrist(v):
    made=object.__new__(Wrist); made.__dict__.update(bend=v[:2],twist=v[2],curl=v[3],spread=v[4],tense=v[5],way=None if v[6]!=v[6] else v[6:9],rate=v[9:12],rest=None if v[12]!=v[12] else v[12:15],
                                                     at=None if v[15]!=v[15] else v[15:18],goes=v[18:])
    return made


def _known_row(aware):
    if len(aware)>KNOWN: raise ValueError(f'A player keeps at most {KNOWN} others in mind')
    return _pack['aware'](*(v for key,since,last in aware for v in (number(key),since,last)),*(NONE,)*(3*(KNOWN-len(aware))))


def _swerve(v): return None if v[0]!=v[0] else (_intended(v[:11]),v[11])


def _made(player):
    p,none,pack=player,_no,_pack; pose,leap=p.pose,p.leap
    return b''.join((
        gait_row(p.gait) if p.gait is not None else none['gait'],
        pack['moving'](*p.state,p.facing,*(p.sway or (NONE,)*6),*p.awaited,*p.tipping,p.upset_at,p.spin,p.luck),
        pack['active'](*_intent(p.active)),none['pending'] if p.pending is None else pack['pending'](*_intent(p.pending)),
        none['jump'] if p.jump is None else pack['jump'](p.jump.launched_at,p.jump.speed,p.jump.recovery,*p.jump.push,*p.jump.given,*p.jump.lean),
        none['dive'] if p.dive is None else _dive_row(p.dive),none['command'] if p.control is None else _known(_commands,p.control,_command_row),
        pack['traits'](p.height,p.mass,NONE if p.strength is None else p.strength,NONE if p.balance is None else p.balance,p.capacity['top'] if p.capacity else NONE,p.reaction,p.judgement,p.freshness,
            p.grip,*p.turf,p.theatre,p.reading,p.bravery,p.wet,*((leap['height'],leap['agility'],leap['balance'],leap.get('recovery',NONE)) if leap else (NONE,)*4)),
        none['stance'] if pose is None else pack['stance'](*pose.lean,*(v for foot in pose.feet for v in foot or (NONE,NONE)),pose.low),
        none['wants'] if p.arms==(None,None) else pack['wants'](*(v for want in p.arms for v in ((number(want.player),want.push,want.grip) if want else _spot))),
        pack['side_on'](p.side_on),none['weight'] if p.weight is None else pack['weight'](*p.weight[0],*p.weight[1:]),
        none['hurt'] if p.hurt is None else pack['hurt'](ZONES.index(_side(p.hurt[0])[1]),_side(p.hurt[0])[0],*p.hurt[1:]),
        none['swerve'] if p.swerve is None else pack['swerve'](*_intent(p.swerve[0]),p.swerve[1]),
        none['hands'] if p.hands==(None,None) else pack['hands'](*(v for hand in p.hands for v in _hand_row(hand))),
        none['swung'] if p.swung==(None,None) else pack['swung'](*(v for s in p.swung for v in ((*s.turn,s.bend,*s.turning,s.bending,*s.went) if s else (NONE,)*11))),
        pack['aside'](*(v for aside in p.aside for v in aside)),
        pack['back'](*(p.bent or (0.,0.)),p.squared,*(p.gaze or (NONE,)*4)),pack['wrists'](*(v for wrist in p.wrists for v in _wrist_row(wrist))),_known_row(p.aware)))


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
    """What is not as it was, but for what the player had already: (new fields, its intent, its next, its action): each of
    these three None if it is as it was, else a row, or b'' for none."""
    x,y,vx,vy,facing,*sway,ax,ay,tx,ty,upset_at,spin,luck=_read['moving'](out,_at['moving'].start)
    fields=dict(state=(x,y,vx,vy),facing=facing,sway=None if sway[0]!=sway[0] else tuple(sway),awaited=(ax,ay),tipping=(tx,ty),upset_at=upset_at,spin=spin,luck=luck)
    def new(part): return out[_at[part]]!=row[_at[part]]
    def read(part): return _read[part](out,_at[part].start)
    if style and new('gait'): fields['gait']=_gait(out,style)
    if out[_met]!=row[_met]:
        (fields['side_on'],),weight,hurt=map(read,('side_on','weight','hurt')); hands,swung,aside,(bx,by,fields['squared'],*gaze),wrists,aware=map(read,('hands','swung','aside','back','wrists','aware'))
        fields.update(weight=None if weight[3]!=weight[3] else (weight[:3],*weight[3:]),hands=(_hand(hands[:22]),_hand(hands[22:])),swung=(_swung(swung[:11]),_swung(swung[11:])),aside=(aside[:3],aside[3:]),
                      bent=(bx,by) if bx or by else None,gaze=None if gaze[0]!=gaze[0] else tuple(gaze),wrists=(_wrist(wrists[:21]),_wrist(wrists[21:])),
                      aware=tuple((_keys[int(aware[n])],*aware[n+1:n+3]) for n in range(0,3*KNOWN,3) if aware[n]==aware[n]))
        if new('hurt'): part,side,*how=hurt; fields['hurt']=(('' if side!=side else 'right_' if side else 'left_')+ZONES[int(part)],*how)
        if new('swerve'): fields['swerve']=_swerve(read('swerve'))
    if out[_does]==row[_does]: return fields,None,None,None
    if new('jump'): v=read('jump'); fields['jump']=None if v[0]!=v[0] else Jump(*v[:3],v[3:5],v[5:9],v[9:])
    if new('dive'): v=read('dive'); fields['dive']=None if v[0]!=v[0] else _dive(v)
    return fields,*(None if not new(part) else b'' if out[_at[part]]==_no[part] else out[_at[part]] for part in ('active','pending','command'))


def _came(player,out,fields,active,pending,control):
    """The player as a row that came of its own has it."""
    after=object.__new__(type(player)); own=after.__dict__; own.update(player.__dict__); own.update(fields)
    if active is not None: own['active']=player.pending if player.pending is not None and _pack['pending'](*_intent(player.pending))==active else _intended(_read['active'](active))
    if pending is not None: own['pending']=_intended(_read['pending'](pending)) if pending else None
    if control is not None: own['control']=_command(_read['command'](control)) if control else None
    _remember(_rows,after,out)
    return after


def results(what,player,key,ask,many=1):
    """The players that come of asking ``what`` of this one. What was asked before of one with a stride is not worked out
    again: every option a passer weighs plays the same players on through the same ticks. ``ask`` fills a buffer with their rows."""
    row=player_row(player); asked=key is not None and player.gait is not None and (what,row,*key); known=_worked.get(asked)
    if known is None:
        size=len(row); buffer=_one if many==1 else ctypes.create_string_buffer(size*many); trouble=ask(row,buffer)
        if trouble: raise ValueError(TROUBLE[trouble])
        raw=buffer.raw; rows=[raw] if many==1 else [raw[n*size:(n+1)*size] for n in range(many)]
        known=[(out,*_changes(player.gait and player.gait.style,row,out)) for out in rows]
        if asked:
            if len(_worked)>KEPT: _worked.clear()
            _worked[asked]=known
    return [_came(player,*one) for one in known]


def together(ask,players,*others):
    """The players that come of asking about them all at once. ``ask`` takes how many there are, their rows, those of each of ``others``
    ({key: player} too), their numbers and a buffer for what comes of them."""
    many=len(players); rows=[player_row(player) for player in players.values()]; out=ctypes.create_string_buffer(many*_end); held=ctypes.c_char_p*many
    trouble=ask(many,held(*rows),*(held(*(player_row(other[key]) for key in players)) for other in others),(ctypes.c_double*many)(*map(number,players)),out)
    if trouble: raise ValueError(TROUBLE[trouble])
    raw=out.raw; after={}
    for n,(key,player) in enumerate(players.items()):
        one=raw[n*_end:(n+1)*_end]; after[key]=_came(player,one,*_changes(player.gait and player.gait.style,rows[n],one))
    return after
