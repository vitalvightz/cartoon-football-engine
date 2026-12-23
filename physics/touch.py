"""Which bodies are touching the ball, and letting go."""
from ball import BALL_RADIUS, BodyControl, FootControl, MovingContact, PHYSICS_DT, nearest_part, room
from .zones import body_zones, closing_speed

# A 0.1 mm release tolerance prevents grazing swept contacts from
# being rediscovered due to numerical interpolation error.
RELEASE_TOLERANCE=1e-4


def still_touching(ball, players, keys, time, limits):
    """The body zones of ``keys`` that touch the ball, by player: those the
    contact solver sweeps over the next tick, so a turning or swinging limb is
    judged by the surface velocity the solver would use."""
    return {key:[nearest_part(zone,ball.position) for zone in swept_bodies({key:players[key]},time,time+PHYSICS_DT,limits,time_origin=time)
                 if room(zone,ball.position)<=BALL_RADIUS+RELEASE_TOLERANCE] for key in keys if key in players}


def overlapping(ball, players, excluded, time, limits):
    """Players a caller excluded whole (a kicker at launch) whose bodies still overlap the ball."""
    return {key for key,zones in still_touching(ball,players,excluded,time,limits).items() if zones}


def still_struck(ball, players, struck, time, limits):
    """The body parts just hit that still overlap the ball: {(player, zone): when}.

    Skipping them suppresses numerical rediscovery of a contact already
    resolved. The player's other parts meet the ball as ever, and so does this
    one once it closes on the ball faster than the release tolerance per tick,
    but never at the very instant (trace time) it was resolved.
    """
    touching=still_touching(ball,players,{key for key,_ in struck},time,limits)
    kept={}
    for (key,part),at in struck.items():
        zones=[z for z in touching.get(key,()) if z.zone==part]
        if zones and (at==ball.elapsed or not any(closing_speed(ball,z)*PHYSICS_DT>RELEASE_TOLERANCE for z in zones)):
            kept[key,part]=at
    return kept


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


def swept_bodies(players,start,end,limits,*,time_origin=0.):
    """Linear body-zone sweeps over one tick, including rotation and jump."""
    dt=end-start
    if dt<=0: return ()
    contacts=[]
    for key,player in players.items():
        cuts=[start,end]
        if player.dive:
            cuts.extend(t for t in (player.dive.launched_at,player.dive.landing_at,player.dive.ready_at) if start<t<end)
            if player.dive.ground_decel and start<player.dive.ready_at-player.dive.rising<end:
                cuts.append(player.dive.ready_at-player.dive.rising)
        command=player.control
        if command is not None:
            segments=2 if isinstance(command,BodyControl) else len(command.sweep.waypoints)+1
            cuts.extend(t for i in range(segments+1)
                        if start<(t:=command.ready_at+i*(command.end_at-command.ready_at)/segments)<end)
        cuts=sorted(set(cuts))
        current=player
        for lo,hi in zip(cuts,cuts[1:]):
            future=current.advance(lo,hi,**limits)
            # Cuts a rounding error apart are one moment: dividing by them gives no speed.
            if hi-lo<1e-9 or hi-time_origin<=lo-time_origin:
                current=future;continue
            active=command is not None and command.ready_at<=(lo+hi)/2<command.end_at
            sliding=player.dive and player.dive.ground_decel and player.dive.launched_at<=(lo+hi)/2<player.dive.ready_at-player.dive.rising and isinstance(command,FootControl) and command.action=='tackle_contact'
            initial_zones=body_zones(key,current,lo)
            final_zones=body_zones(key,future,hi)
            neutral_start=body_zones(key,current,lo,include_control=False) if active else initial_zones
            neutral_end=body_zones(key,future,hi,include_control=False) if active else final_zones
            for a,b,na,nb in zip(initial_zones,final_zones,neutral_start,neutral_end):
                velocity=tuple((y-x)/(hi-lo) for x,y in zip(a.centre,b.centre))
                centre=tuple(x-v*(lo-time_origin) for x,v in zip(a.centre,velocity))
                quality=command.quality if (active or sliding) and a.zone in ((command.zone,) if isinstance(command,BodyControl) else (command.sweep.zone,command.second.zone if command.second else None)) else None
                action=command.action if quality is not None and isinstance(command,FootControl) else None
                turn=(0.,0.,0.) if a.axis is None else tuple((y-x)/(hi-lo) for x,y in zip(a.axis,b.axis))
                axis=a.axis and tuple(x-t*(lo-time_origin) for x,t in zip(a.axis,turn))
                swing=tuple(v-(y-x)/(hi-lo) for v,x,y in zip(velocity,na.centre,nb.centre)) if active else (0.,0.,0.)
                swing_turn=tuple(v-(y-x)/(hi-lo) for v,x,y in zip(turn,na.axis,nb.axis)) if active and a.axis else (0.,0.,0.)
                contacts.append(MovingContact(key,centre,velocity,a.radius,a.zone,hi-time_origin,
                                              swing,lo-time_origin,quality,action,axis,turn,swing_turn,a.taper))
            current=future
    return tuple(contacts)
