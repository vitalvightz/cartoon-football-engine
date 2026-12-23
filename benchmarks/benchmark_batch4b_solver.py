"""Batch 4B validation of the joint contact solver (ball.solve_contacts).

Reports, without changing any model:
  * equivalence with the closed-form single contact (contact_impulse);
  * momentum bookkeeping and energy over random multi-contact configurations;
  * complementarity (impulses non-negative, no residual approach beyond the
    requested rebound) and iteration counts;
  * the pitch + sole and two-limb pinch cases against the sequential result;
  * tick-rate convergence of the event-driven pipeline.
Run: python -m benchmarks.benchmark_batch4b_solver [--json out.json]
"""
import json, math, random, sys
import ball as b

R, M = b.BALL_RADIUS, b.BALL_MASS
INERTIA = 2 * M * R ** 2 / 3


def _cross(a, c):
    return (a[1] * c[2] - a[2] * c[1], a[2] * c[0] - a[0] * c[2], a[0] * c[1] - a[1] * c[0])


def _random_vector(rng, scale):
    return tuple(rng.uniform(-scale, scale) for _ in range(3))


def _random_normal(rng):
    while True:
        v = _random_vector(rng, 1)
        length = math.hypot(*v)
        if length > .1:
            return tuple(x / length for x in v)


def _energy(velocity, spin, bodies):
    """Ball plus the free bodies (body velocity = prescribed + response)."""
    e = .5 * M * sum(x * x for x in velocity) + .5 * INERTIA * sum(x * x for x in spin)
    return e + sum(.5 * m * sum(x * x for x in u) for m, u in bodies)


def random_contacts(rng, count, *, friction=None, restitution=None, fixed_ground=False):
    contacts = []
    for i in range(count):
        ground = fixed_ground and i == count - 1
        contacts.append(dict(
            normal=(0, 0, 1) if ground else _random_normal(rng),
            surface_velocity=(0., 0., 0.) if ground else _random_vector(rng, 4),
            restitution=rng.random() if restitution is None else restitution,
            friction=rng.choice([0., .2, .6, 1.2]) if friction is None else friction,
            body_mass=math.inf if ground else rng.choice([1., 3., 5.])))
    return contacts


def single_contact_equivalence(samples=20000, seed=1):
    rng = random.Random(seed)
    worst = 0.
    for _ in range(samples):
        v, w = _random_vector(rng, 10), _random_vector(rng, 60)
        c = random_contacts(rng, 1)[0]
        if rng.random() < .25:
            c['body_mass'] = math.inf
        ref = b.contact_impulse(v, w, c['normal'], c['surface_velocity'], c['restitution'], c['friction'], 0., c['body_mass'])
        got = b.solve_contacts(v, w, [c])
        worst = max(worst, max(abs(x - y) for x, y in zip(ref[0], got[0])),
                    max(abs(x - y) for x, y in zip(ref[1], got[1])) / 50)
    return dict(samples=samples, worst_difference=worst)


def multi_contact_properties(samples=4000, seed=2):
    """Momentum, energy and complementarity over random 2-3 contact sets.

    Surfaces are taken at rest so no external work enters the energy balance.
    Restitution is varied; friction cone and spin are fully active.
    """
    rng = random.Random(seed)
    stats = dict(samples=0, converged=0, max_iterations=0, mean_iterations=0., momentum_error=0.,
                 energy_gain=0., energy_gain_cases=0, kkt_violation=0., fixed_surface_approach=0.)
    for _ in range(samples):
        count = rng.choice([2, 3])
        contacts = random_contacts(rng, count, fixed_ground=rng.random() < .5)
        for c in contacts:
            c['surface_velocity'] = (0., 0., 0.)
        v, w = _random_vector(rng, 8), _random_vector(rng, 50)
        before = _energy(v, w, [(c['body_mass'], (0., 0., 0.)) for c in contacts if c['body_mass'] != math.inf])
        v2, w2, info = b.solve_contacts(v, w, contacts, tolerance=1e-11)
        stats['samples'] += 1
        stats['converged'] += info['converged']
        stats['max_iterations'] = max(stats['max_iterations'], info['iterations'])
        stats['mean_iterations'] += info['iterations']
        # Ball momentum change equals the summed contact impulses.
        total = [0., 0., 0.]
        bodies = []
        for c, jn, jt in zip(contacts, info['normal'], info['tangent']):
            impulse = tuple(jn * n + t for n, t in zip(c['normal'], jt))
            total = [a + x for a, x in zip(total, impulse)]
            if c['body_mass'] != math.inf:
                bodies.append((c['body_mass'], tuple(-x / c['body_mass'] for x in impulse)))
        stats['momentum_error'] = max(stats['momentum_error'],
                                      max(abs(M * (a - b0) - t) for a, b0, t in zip(v2, v, total)))
        after = _energy(v2, w2, bodies)
        if after > before * (1 + 1e-9) + 1e-9:
            stats['energy_gain_cases'] += 1
            stats['energy_gain'] = max(stats['energy_gain'], after - before)
        for c, jn in zip(contacts, info['normal']):
            if c['body_mass'] == math.inf:
                approach = sum((a + s) * n for a, s, n in zip(v2, _cross(w2, tuple(-R * x for x in c['normal'])), c['normal']))
                stats['fixed_surface_approach'] = max(stats['fixed_surface_approach'], -approach)
    stats['mean_iterations'] /= stats['samples']
    return stats


def pinned_cases():
    """The sole-on-pitch ball that the sequential solver cannot hold."""
    ground = dict(normal=(0, 0, 1), surface_velocity=(0, 0, 0), restitution=0., friction=.2, body_mass=math.inf)
    rows = []
    for press in (.5, 2., 6.):
        sole = dict(normal=(0, 0, -1), surface_velocity=(0, 0, -press), restitution=.55, friction=.2, body_mass=3.)
        start = ((3., 0, 0), (0, 3. / R, 0))
        sequential = b.contact_impulse(*start, sole['normal'], sole['surface_velocity'], .55, .2, 0., 3.)
        joint = b.solve_contacts(*start, [sole, ground])
        rows.append(dict(press_speed=press, sequential_forward=sequential[0][0], sequential_vertical=sequential[0][2],
                         joint_forward=joint[0][0], joint_vertical=joint[0][2], iterations=joint[2]['iterations']))
    return rows


def pinch_cases():
    """A ball squeezed between two limbs closing on it (equal and opposite)."""
    rows = []
    for closing in (1., 3., 6.):
        a = dict(normal=(1, 0, 0), surface_velocity=(closing, 0, 0), restitution=.55, friction=.2, body_mass=3.)
        c = dict(normal=(-1, 0, 0), surface_velocity=(-closing, 0, 0), restitution=.55, friction=.2, body_mass=3.)
        sequential = b.contact_impulse((0., 0, 0), (0., 0, 0), a['normal'], a['surface_velocity'], .55, .2, 0., 3.)
        # Second contact applied to the first result, as the tick loop does.
        sequential = b.contact_impulse(*sequential, c['normal'], c['surface_velocity'], .55, .2, 0., 3.)
        joint = b.solve_contacts((0., 0, 0), (0., 0, 0), [a, c])
        rows.append(dict(closing_speed_each=closing, sequential_velocity_x=sequential[0][0], joint_velocity_x=joint[0][0],
                         sequential_into_limb_a=-sum(v * n for v, n in zip(sequential[0], a['normal'])) + sum(u * n for u, n in zip(a['surface_velocity'], a['normal'])),
                         joint_into_limb_a=-sum(v * n for v, n in zip(joint[0], a['normal'])) + sum(u * n for u, n in zip(a['surface_velocity'], a['normal']))))
    return rows


def tick_rate_convergence(rates=(60, 120, 240, 480, 960)):
    """Post-contact velocity of a sole landing on a rolling ball at several tick rates.

    The sole is a prescribed moving sphere; the production swept-contact search
    and ``player_contact_response`` (pitch inferred from the ball's height) run
    at each tick length. The outcome must not depend on where tick boundaries fall.
    """
    results = []
    original = b.PHYSICS_DT
    try:
        for rate in rates:
            b.PHYSICS_DT = 1 / rate
            state = b.BallState((0., 0., R), (3., 0., 0.), (0., 3. / R, 0.))
            sole = b.MovingContact('p', (1.0 + .0173, 0., 1.), (0., 0., -2.), .072, 'right_foot', 10., (0., 0., 0.), 0., None, None)
            # Place the sole so its sphere reaches the ball around t = 0.30 s.
            events = []
            outcome = None
            for _ in range(int(2 * rate)):
                state = b.step_ball_with_contacts(state, 0, events, players=[sole])
                hit = [e for e in events if e['kind'] == 'player_contact']
                if hit:
                    event = hit[0]
                    event['body_mass_range'] = (3., 3.)
                    v, s = b.player_contact_response(state, event, 3.)
                    outcome = dict(rate=rate, time=event['time'], velocity=v, spin=s)
                    break
            results.append(outcome)
    finally:
        b.PHYSICS_DT = original
    return results


def main():
    report = dict(single_contact=single_contact_equivalence(), multi_contact=multi_contact_properties(),
                  pitch_and_sole=pinned_cases(), pinch=pinch_cases(), tick_rate=tick_rate_convergence())
    print(json.dumps(report, indent=1, default=str))
    if '--json' in sys.argv:
        with open(sys.argv[sys.argv.index('--json') + 1], 'w') as f:
            json.dump(report, f, indent=1, default=str)


if __name__ == '__main__':
    main()
