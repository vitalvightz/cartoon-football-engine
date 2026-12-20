"""Shared ball/player clock. No tactical decisions or contact response."""
from ball import PHYSICS_DT, step_ball_with_events


def advance_tick(ball, players, *, limits, contacts=(), **ball_options):
    """Advance immutable snapshots to the same instant, including terminal contacts.

    Contacts are supplied by the caller until live body sweeps are integrated.
    Ball elapsed time is the authoritative clock.
    """
    start=ball.elapsed
    updated,events=step_ball_with_events(ball,players=contacts,**ball_options)
    end=updated.elapsed
    if end<start or end-start>PHYSICS_DT+1e-10:
        raise ValueError('Invalid shared physics interval')
    return updated,{key:player.advance(start,end,**limits) for key,player in players.items()},events
