import math
import random
from unittest.mock import patch

import engine
import engine_legacy
import movement


def verify():
    # The legacy match is now deliberately different; check isolation, not parity.
    home, away = engine.fixtures()[1][0]
    with patch.object(movement, 'support_targets', side_effect=AssertionError('Legacy support called by detailed engine')):
        engine.match(engine.new(), home, away, random.Random(42))
    with patch.object(movement, 'support_targets', wraps=movement.support_targets) as support:
        result = engine_legacy.match(engine.new(), home, away, random.Random(42))
        assert support.called
    assert result == engine_legacy.match(engine.new(), home, away, random.Random(42))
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


if __name__ == '__main__':
    verify()
