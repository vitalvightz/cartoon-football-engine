"""Bounded physical pass geometry audit; no production rules are changed."""
import argparse
import itertools
import json
import math
import random
from statistics import mean
from unittest.mock import patch

import engine

CHEST_WIDTH = .486  # nominal model geometry, not a collision determination


def hull_area(points):
    points = sorted(set(points))
    def half(seq):
        hull = []
        for p in seq:
            while len(hull) >= 2:
                a, b = hull[-2:]
                if (b[0]-a[0])*(p[1]-a[1]) > (b[1]-a[1])*(p[0]-a[0]):
                    break
                hull.pop()
            hull.append(p)
        return hull
    hull = half(points)[:-1] + half(reversed(points))[:-1]
    return abs(sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(hull,hull[1:]+hull[:1])))/2


def shape(own, opponents, roles):
    outfield = {k:p for k,p in own.items() if roles[k] != 'GK'}
    points = list(outfield.values())
    pairs = [math.dist(a,b) for a,b in itertools.combinations(points,2)]
    centre = tuple(map(mean, zip(*points)))
    lines = [[p[0] for k,p in outfield.items() if roles[k] in group]
             for group in ('CB LB RB'.split(), 'DM CM AM LM RM'.split(), 'ST LW RW'.split())]
    gaps = [abs(mean(a)-mean(b)) if a and b else None for a,b in zip(lines,lines[1:])]
    return dict(length=max(p[0] for p in points)-min(p[0] for p in points),
                width=max(p[1] for p in points)-min(p[1] for p in points),
                stretch=mean(math.dist(p,centre) for p in points), area=hull_area(points),
                pair_mean=mean(pairs), pair_min=min(pairs), pair_max=max(pairs),
                nearest_teammate=[min(math.dist(p,q) for j,q in outfield.items() if j!=k)
                                  for k,p in outfield.items()],
                nearest_opponent=[min(math.dist(p,q) for q in opponents.values()) for p in points],
                gk_nearest=min((math.dist(p,q) for k,p in own.items() if roles[k]=='GK'
                                for q in points),default=None),
                nominal_line_gaps=gaps, close_teammate_pairs=sum(d<CHEST_WIDTH for d in pairs))


def lane_gap(origin,target,opponents):
    dx,dy = (b-a for a,b in zip(origin,target))
    length2 = dx*dx+dy*dy
    gaps = []
    for p in opponents:
        t = ((p[0]-origin[0])*dx+(p[1]-origin[1])*dy)/length2
        if 0<t<1:
            gaps.append(math.dist(p,(origin[0]+t*dx,origin[1]+t*dy)))
    return min(gaps,default=None)


def closing(carrier,defender):
    dx,dy = carrier[0]-defender[0],carrier[1]-defender[1]
    gap = math.hypot(dx,dy)
    return ((defender[2]-carrier[2])*dx+(defender[3]-carrier[3])*dy)/gap if gap else None


def run(fixture,seed,limit):
    home,away = engine.fixtures()[0][fixture]
    state = engine.new()
    engine.add_benches(state)
    roles = {k:p['pos'] for k,p in state['players'].items()}
    frames = []
    launch = engine.PhysicalFrame.launch
    def capture(frame,kicker,*args,**kwargs):
        frames.append((frame.clock,kicker,frame.ball.position,
                       {k:tuple(p.state) for k,p in frame.players.items()}))
        return launch(frame,kicker,*args,**kwargs)
    with patch.object(engine.PhysicalFrame,'launch',capture):
        result = engine.match(state,home,away,random.Random(seed),physical_pass_limit=limit)
    actions = result['actions']
    if not actions:
        raise AssertionError('No committed actions')
    if len(frames)!=len(actions) and not (result['stop_reason']=='handling_review' and len(frames)==len(actions)+1):
        raise AssertionError('Launch/action mismatch')
    for index,(action,(clock,carrier,origin,states)) in enumerate(zip(actions,frames)):
        assert len(states)==22 and clock==action['start_clock'] and origin==action['physical_start']
        assert all(math.isfinite(v) for s in states.values() for v in s)
        team = carrier.split('/')[0]
        own = {k:s[:2] for k,s in states.items() if k.startswith(team+'/')}
        other = {k:s[:2] for k,s in states.items() if k not in own}
        defenders = {k:p for k,p in other.items() if roles[k]!='GK'}
        nearest = min(defenders,key=lambda k:math.dist(origin[:2],defenders[k]))
        gap = math.dist(origin[:2],defenders[nearest])
        assert math.isclose(gap,action['passer_nearest_defender'],abs_tol=1e-8)
        target = action['intended_target']
        distance = math.dist(origin[:2],target)
        assert math.isclose(distance,action['intended_distance'],abs_tol=1e-8)
        receiver = action['intended_receiver']
        sign = 1 if team==home else -1
        advance = sign*(target[0]-origin[0])
        depth = origin[0] if team==home else 105-origin[0]
        contact = action['first_contact']
        yield dict(fixture=fixture, seed=seed, index=index, clock=clock, team=team,
                   carrier=carrier, receiver=receiver, origin=origin,target=target,
                   intended_distance=distance, advance=advance, zone=min(2,int(depth/35)),
                   completed=action['completed'], holder=action['actual_holder'],
                   launch_speed=math.hypot(*action['launch_velocity']),
                   first_contact=contact, first_contact_distance=math.dist(origin[:2],contact['position'][:2]) if contact else None,
                   end=action['physical_end'], end_clock=action['physical_clock'],
                   ball_gap=gap, carrier_gap=math.dist(own[carrier],defenders[nearest]),
                   nearest_defender=nearest, closing_speed=closing(states[carrier],states[nearest]),
                   receiver_gap=min(math.dist(own[receiver],p) for p in defenders.values()),
                   lane_gap=lane_gap(origin[:2],target,defenders.values()),
                   ip=shape(own,other,roles), oop=shape(other,own,roles),
                   cross_close_pairs=sum(math.dist(p,q)<CHEST_WIDTH for p in own.values() for q in other.values()),
                   players={k:dict(state=s,nominal_role=roles[k]) for k,s in states.items()})
    yield dict(fixture=fixture,seed=seed,stop=result['stop_reason'],n=len(actions),clock=result['clock'])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--limit',type=int,default=4)
    args=parser.parse_args()
    for fixture,seeds in enumerate(((0,1,2,3,8,10),(0,1,2),(0,1,2))):
        for seed in seeds:
            for row in run(fixture,seed,args.limit):
                print(json.dumps(row,allow_nan=False,separators=(',',':')),flush=True)
