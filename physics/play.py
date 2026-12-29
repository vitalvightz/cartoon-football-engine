"""Handing the ball and the players to the C++ together, and reading back what came of it (native/physics/calls.cpp)."""
import ctypes
import math
from contextlib import contextmanager
from ball import CONTACT_ACTION_ZONES, EFFECTIVE_MASS_RANGES, effective_mass_range
from ball.bounds import KINDS, SIDES
from ball.ground import world_row
from ball.motion import _row, _state
from movement.player_row import _changes, _came, _end, limit_row, number, player_row
from movement.stepping import TROUBLE
from native import library
from . import settings
from .constants import CLOTH_GRIP, SKIN_GRIP
from .zones import with_gait

NONE=math.nan
EVENT,TOUCH,BALL=23,12,8*11      # numbers in a row of each
MODES=('held','moving','retained')
ZONES=('neck','head','torso','chest','foot','shin','thigh','arm','hand','body')
NAMES=[prefix+zone for zone in ZONES for prefix in ('','left_','right_')]
NAMED={name:float(n) for n,name in enumerate(NAMES)}
ACTIONS=tuple(CONTACT_ACTION_ZONES)
# For scenes that need it: 1 for each key that gets ready for no hit, 2 for one that gets out of nobody's way, 4 for one that flinches from no ball,
# 8 for one that keeps its hands down, 16 for one no rival's limbs scare, or their sum.
heedless={}
def minds(players): return (heedless.get(key,0)|(0 if settings.GUARD_FACE else 8)|(0 if settings.MIND_LIMBS else 16) for key in players)
_double=ctypes.c_double
_pointer=ctypes.POINTER(_double)


class Scene(ctypes.Structure):
    """A ball and players at a moment: what every question about them together starts from."""
    _fields_=[('many',ctypes.c_int),*((name,ctypes.c_void_p) for name in ('players','starts','own','limits','world','ball','who','rank','heedless','grips')),
              ('origin',_double),('connected',ctypes.c_bool),('excluded',ctypes.c_char_p)]

    def __init__(self,ball,players,limits,time_origin,surface=None,atmosphere=None,properties=None,exclude=()):
        many=len(players); held=ctypes.c_char_p*many; numbers=_double*many
        connected=settings.CONNECTED_LEG_GEOMETRY; order={key:n for n,key in enumerate(sorted(players,key=str))}
        # Anyone without a stride yet takes one up with the first tick.
        self.set_off={key:with_gait(key,player,time_origin+ball.elapsed) if connected else player for key,player in players.items()}
        self.given,self.keys=players,list(players); rows=held(*map(player_row,players.values()))
        # (What C++ is only shown stays alive with this.)
        self.kept=(rows,held(*map(player_row,self.set_off.values())),held(*(limit_row(limits,player.capacity) for player in players.values())),
                   ctypes.create_string_buffer(limit_row(limits,None)),ctypes.create_string_buffer(world_row(surface,atmosphere,properties)),
                   _row(ball),
                   numbers(*map(number,players)),numbers(*map(order.get,players)),numbers(*minds(players)),(_double*4)(*SKIN_GRIP,*CLOTH_GRIP))
        super().__init__(many,*(ctypes.cast(part,ctypes.c_void_p) for part in self.kept),time_origin,connected,bytes(key in exclude for key in players))

    def ask(self,what,*rest):
        """Have the C++ do ``what`` with it. Trouble there is an error here."""
        global _asking
        was,_asking=_asking,self
        try: trouble=getattr(library(),'physics_'+what)(ctypes.byref(self),*rest)
        finally: _asking=was
        if trouble: raise (RuntimeError if trouble>10 else ValueError)(TROUBLE[trouble])

    def came(self):
        """The ball and the players after it, and a reader of the happenings it left."""
        ball=ctypes.create_string_buffer(BALL); out=ctypes.create_string_buffer(max(1,self.many*_end)); rows=_pointer()
        library().physics_came(ball,out,ctypes.byref(rows))
        return _state(ball),self.players_of(out.raw),Happenings(rows,self.keys)

    def planned(self):
        """Read planned cues. The players have not taken their first tick."""
        ball=ctypes.create_string_buffer(BALL); out=ctypes.create_string_buffer(max(1,self.many*_end)); rows=_pointer()
        library().physics_came(ball,out,ctypes.byref(rows))
        return self.players_of(out.raw,planned=True)

    def players_of(self,raw,keys=None,planned=False):
        after={}
        for n,key in enumerate(self.keys if keys is None else keys):
            player=self.given[key]
            one=raw[n*_end:(n+1)*_end]
            was=player if planned else self.set_off[key]
            after[key]=player if one==player_row(player) else _came(was,one,*_changes(was.gait and was.gait.style,player_row(was),one))
        return after


_asking=None


class Happenings:
    """Reads the rows the C++ leaves, one after another."""
    def __init__(self,rows,keys): self.rows,self.keys,self.at=rows,keys,0

    def number(self): self.at+=1; return self.rows[self.at-1]
    def numbers(self,many): self.at+=many; return self.rows[self.at-many:self.at]
    def many(self,more=()): return [self.event(more) for _ in range(int(self.number()))]

    def event(self,more=()):
        """What happened, as a dict; ``more`` are the loose parts the ball could also meet."""
        v=tuple(self.numbers(EVENT)); kind=(*KINDS,'controlled')[int(v[0])]; event=dict(kind=kind,position=v[3:6],time=v[2])
        if kind=='controlled': return dict(event,player=self.keys[int(v[6])],mode=MODES[int(v[1])])
        if kind not in ('ground','goal_frame'): event['side']=SIDES[int(v[1])]
        if kind=='player_contact':
            who,velocity,swing=int(v[6]),v[11:14],v[18:21]; zone=None if who>=0 else more[-1-who]
            if zone is None: event.update(player=self.keys[who],zone=NAMES[int(v[7])])
            else: event.update(player=zone.player,zone=zone.zone)
            event.update(normal=v[8:11],surface_velocity=velocity,swing_velocity=swing,body_velocity=tuple(a-b for a,b in zip(velocity,swing)),body_mass_range=v[14:16])
            quality,action=(v[16],None if v[17]!=v[17] else ACTIONS[int(v[17])]) if zone is None else (zone.control_quality,zone.action)
            if zone is not None:
                part=zone.zone.split('_')[-1]; event['body_mass_range']=effective_mass_range(zone.zone) or (EFFECTIVE_MASS_RANGES['torso'] if zone.zone=='body' else None)
                action=action or ('header' if part=='head' else part+'_control')
            if quality is not None and quality==quality: event.update(action=action,control_quality=quality)
        beside=self.beside(v[22])
        if beside: event['companions']=beside
        return event

    def beside(self,many):
        out=[]
        for _ in range(int(many)):
            v=tuple(self.numbers(TOUCH))
            out.append(dict(player=self.keys[int(v[0])],zone=NAMES[int(v[1])],normal=v[2:5],surface_velocity=v[5:8],action=None if v[11]!=v[11] else ACTIONS[int(v[11])],
                            control_quality=None if v[10]!=v[10] else v[10],body_mass_range=v[8:10]))
        return tuple(out)


def contact_row(event,keys):
    """A contact with a player as the numbers its C++ takes. Whoever is not among ``keys`` is nobody in particular."""
    order={key:n for n,key in enumerate(keys)}; three=(0.,0.,0.)
    def touch(met):
        masses=met.get('body_mass_range') or EFFECTIVE_MASS_RANGES['torso']; action,quality=met.get('action'),met.get('control_quality')
        return (order.get(met['player'],-1.),NAMED.get(met['zone'],NAMED['body']),*met['normal'],*met['surface_velocity'],*masses,NONE if quality is None else quality,NONE if action is None else float(ACTIONS.index(action)))
    beside=event.get('companions',())
    row=(6.,4.,event.get('time',0.),*event.get('position',three),*touch(event),*event.get('swing_velocity',three),0.,float(len(beside)),*(v for met in beside for v in touch(met)))
    return (_double*len(row))(*row)


@contextmanager
def watching(seen):
    """While it lasts, ``seen(ball, players, ball after, players after, events, time origin)`` is told of every tick, also of those within a longer question."""
    def tells():
        asked=_asking; many=asked.many; was,now=(ctypes.create_string_buffer(max(1,many*_end)) for _ in range(2)); before,after=(ctypes.create_string_buffer(BALL) for _ in range(2))
        origin,rows,who=_double(),_pointer(),(_double*many)()
        count=library().physics_seen(before,was,after,now,ctypes.byref(origin),ctypes.byref(rows),who)
        if failed: return
        try:
            by_number={number(key):key for key in asked.keys}
            keys=[by_number[n] for n in who[:count]]
            seen(_state(before),asked.players_of(was.raw,keys),_state(after),asked.players_of(now.raw,keys),Happenings(rows,keys).many(),origin.value)
        except BaseException as error: failed.append(error)      # (an error can not pass through C++)
    failed=[]; call=ctypes.CFUNCTYPE(None)(tells); library().physics_watch(call)
    try: yield
    finally: library().physics_watch(None)
    if failed: raise failed[0]
