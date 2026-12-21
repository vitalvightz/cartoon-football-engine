import random
import engine
import engine_legacy

def verify():
    old, new = engine.new(), engine.new()
    count = 0
    for day in range(old['day'], old['day'] + 6):
        a, b = random.Random(old['seed'] + day), random.Random(new['seed'] + day)
        for home, away in engine.fixtures()[day]:
            x = engine.match(old, home, away, a)
            y = engine_legacy.match(new, home, away, b)
            assert x == y, (day, home, away)
            assert old == new and a.getstate() == b.getstate()
            old['history'].append(x); new['history'].append(y)
            count += 1
            print(f'{count}/30 identical', flush=True)
        old['day'] += 1; new['day'] += 1
    assert old == new

if __name__ == '__main__':
    verify()
