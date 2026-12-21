import math
import random
from unittest.mock import patch

import engine
import engine_legacy
import movement
import passing


def verify():
    # The legacy match is now deliberately different; check isolation, not parity.
    home, away = engine.fixtures()[1][0]
    with patch.object(movement, 'support_targets', side_effect=AssertionError('Legacy support called by detailed engine')):
        engine.match(engine.new(), home, away, random.Random(42))
    with patch.object(movement, 'support_targets', wraps=movement.support_targets) as support:
        result = engine_legacy.match(engine.new(), home, away, random.Random(42))
        assert support.called
    assert result == engine_legacy.match(engine.new(), home, away, random.Random(42))
    long_passes=[p for p in result['pass_events'] if p.get('distance',0)>30 and 'reach_m' in p.get('physics',{})]
    assert long_passes and any(p['completed'] for p in long_passes) and any(not p['completed'] for p in long_passes)
    assert all(not p['completed'] or p['physics']['reachable'] for p in long_passes)
    assert all(p['physics']['terminal']['kind']=='target' for p in long_passes if p['completed'])
    assert all(p['end_xy']==p['physics']['end_xyz'][:2] for p in long_passes if not p['completed'])
    print('Long passes derive completion from the existing trajectory')
    print('Legacy support isolated and deterministic')

    players = {'a': (43, 0), 'b': (54, -8), 'c': (54, 8)}
    low = movement.support_targets((50, 0), players, [(46, 0), (52, -4)], 100, dict.fromkeys(players, 0))
    high = movement.support_targets((50, 0), players, [(46, 0), (52, -4)], 100, dict.fromkeys(players, 1))
    assert low['a'] == (42, 0) and high['a'] != low['a']
    for ball in ((50, 0), (95, 31), (5, -31)):
        targets = movement.support_targets(ball, players, [], max(52.5, ball[0]), dict.fromkeys(players, .8))
        assert targets.keys() <= players.keys()
        assert all(3.15 <= x <= max(52.5, ball[0]) and abs(y) <= 32.3 for x, y in targets.values())
        assert all(math.dist(a, b) >= 2 for a in targets.values() for b in targets.values() if a != b)
        assert len(set(targets.values())) == len(targets)
    print('Mental attributes, legal targets and spacing verified')


def verify_receiver_selection():
    def weights(geometries, room, skill):
        return passing.select_receiver(geometries.__getitem__, lambda *a, **kw: .9,
            [.5, .5], 0, None, lambda k, a: skill, lambda options, weights: weights,
            'carrier', list(geometries), receiver_space=room)

    # Equal safety/progression: proximity and space increase selection odds.
    geometries={'near': (10, 0, 0), 'far': (40, 0, 0)}
    low=weights(geometries, {'near': .5, 'far': .5}, 10)
    high=weights(geometries, {'near': .5, 'far': .5}, 90)
    assert high[0]/high[1] > low[0]/low[1] > 1
    assert high[1] > 0  # Longer passes remain possible.
    geometries={'marked': (20, 0, 0), 'open': (20, 0, 0)}
    marked, free=weights(geometries, {'marked': .1, 'open': .9}, 80)
    assert free > marked
    assert weights({'only': (10, 0, 0)}, {'only': .5}, 80)[0] > 0
    print('Receiver proximity, room and mental attributes verified')


if __name__ == '__main__':
    verify()
    verify_receiver_selection()
