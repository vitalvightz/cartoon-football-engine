"""Which bodies are touching the ball, and letting go."""
import ctypes
from .play import NAMED, NONE, Scene

# A 0.1 mm release tolerance prevents grazing swept contacts from
# being rediscovered due to numerical interpolation error.
RELEASE_TOLERANCE=1e-4


def overlapping(ball, players, excluded, time, limits):
    """Players a caller excluded whole (a kicker at launch) whose bodies still overlap the ball."""
    if not excluded: return set()
    scene=Scene(ball,players,limits,time-ball.elapsed,exclude=excluded); out=ctypes.create_string_buffer(len(players)); scene.ask('overlapping',out)
    return {key for key,still in zip(players,out.raw) if still}


def still_struck(ball, players, struck, time, limits):
    """The body parts just hit that still overlap the ball: {(player, zone): when}.

    Skipping them suppresses numerical rediscovery of a contact already
    resolved. The player's other parts meet the ball as ever, and so does this
    one once it closes on the ball faster than the release tolerance per tick,
    but never at the very instant (trace time) it was resolved.
    """
    struck={hit:when for hit,when in struck.items() if hit[0] in players}
    if not struck: return struck
    order={key:float(n) for n,key in enumerate(players)}; rows=[v for (key,zone),when in struck.items() for v in (order[key],NAMED[zone],NONE if when is None else when)]
    scene=Scene(ball,players,limits,time-ball.elapsed); out=ctypes.create_string_buffer(len(struck)); scene.ask('still_struck',(ctypes.c_double*len(rows))(*rows),len(struck),out)
    return {hit:when for (hit,when),still in zip(struck.items(),out.raw) if still}


def consume_deliberate(event, players, consumed):
    """One deliberate impulse per limb command (measured contact ~10 ms).

    Later contacts from the same, already used command are passive collisions:
    the existing restitution and friction resolve them, and they carry no
    control label. This prevents repeated artificial control impulses. The
    command is identified by player, zone and start time, because the swept
    tick can label a contact after the command itself has expired.
    """
    if event.get('kind')!='player_contact' or event.get('action') is None: return event
    key=event['player']
    command=players[key].control if key in players else None
    identity=(event['zone'],command.ready_at if command is not None else None)
    used=consumed.get(key)
    if used is not None and (command is None or identity==used):
        return {k:v for k,v in event.items() if k not in ('action','control_quality')}
    consumed[key]=identity
    return event
