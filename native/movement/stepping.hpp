// Running, turning and stopping. movement/stepping.py says what each limit means.
#pragma once
#include "maths.hpp"

struct Motion { double x, y, vx, vy, facing; };
struct Intent { double x, y, facing, ready_at, observed_at, expected_at, arrival[2], watch[2], yields; };
struct Limits { double top, accel, brake, turn_rate, side_speed, back_speed, lateral_accel, falloff, turn_slow, brake_taper, load, coast, stops;
    double aside() const { return given(lateral_accel) && lateral_accel ? std::min(accel, lateral_accel) : accel; }      // how hard it goes sideways
};

enum Trouble { FINE = 0, BAD_STEP = 1, STALE_PENDING = 2, BAD_STATE = 3, BAD_DIRECTION_LIMITS = 4, BAD_TURN = 5, BAD_INTERVAL = 6, TOO_LONG = 7, BAD_PART = 8, OUT_OF_REACH = 9, BAD_CLOCK = 10, TOO_MANY = 11, TOO_OFTEN = 12 };

// Towards a target for ``dt``, facing as it does (NaN: whichever way, at the same speed).
Trouble move(Motion &at, const Intent &to, double remaining, double dt, const Limits &limits);
// One step on ``active``, and from when it is ready on ``pending`` (null: none). ``switched``: pending is now in force.
Trouble step(Motion &at, const Intent &active, const Intent *pending, double time, double dt, const Limits &limits, bool &switched);
double travel_facing(const Motion &at, const double target[2], const double watch[2], const Limits &limits, double turn_rate);
double turning_rate(double speed, const Limits &limits);

// Tick by tick on the grid of ``dt`` from ``time`` to ``until``.
struct Question { Motion at; double time, until, dt; Intent active, pending; Limits limits; };
struct Tick { double time; Motion at; double switched; };
constexpr int LONGEST = 10000;                          // ticks; nothing looks further ahead than this
template<class Each> Trouble run(const Question &q, Each each)      // ``each`` sees every row and may stop it
{
    if (!std::isfinite(q.time+q.until+q.dt) || !(q.dt > 0) || q.until < q.time) return BAD_INTERVAL;
    Motion at = q.at;
    const Intent *active = &q.active, *pending = given(q.pending.ready_at) ? &q.pending : nullptr;
    const double first = std::floor(q.time/q.dt), steps = std::ceil(q.until/q.dt)-first;
    if (steps > LONGEST) return TOO_LONG;
    bool on_pending = false;
    for (int i = 0; i < steps; i++) {
        const double from = std::max(q.time, (first+i)*q.dt), to = std::min(q.until, (first+i+1)*q.dt);
        if (!(to > from)) continue;
        bool switched = false;
        if (const Trouble trouble = step(at, *active, pending, from, to-from, q.limits, switched)) return trouble;
        if (switched) { active = pending; pending = nullptr; on_pending = true; }
        if (!each(Tick{to, at, double(on_pending)})) break;
    }
    return FINE;
}
Trouble arrival(const Question &q, V2 target, double radius, Tick &last, double &when);
