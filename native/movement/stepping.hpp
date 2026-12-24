// Running, turning and stopping. movement/stepping.py says what each limit means.
#pragma once
#include <cmath>

// An optional number that was not given is NaN.
inline bool given(double v) { return !std::isnan(v); }

struct Motion { double x, y, vx, vy, facing; };
struct Intent { double x, y, facing, ready_at, observed_at, expected_at, arrival[2], watch[2]; };
struct Limits { double top, accel, brake, turn_rate, side_speed, back_speed, lateral_accel, falloff, turn_slow, brake_taper, load, coast, stops; };

enum Trouble { FINE = 0, BAD_STEP = 1, STALE_PENDING = 2, BAD_STATE = 3, BAD_DIRECTION_LIMITS = 4, BAD_TURN = 5 };

// Towards a target for ``dt``, facing as it does (NaN: whichever way, at the same speed).
Trouble move(Motion &at, const Intent &to, double remaining, double dt, const Limits &limits);
// One step on ``active``, and from when it is ready on ``pending`` (null: none). ``switched``: pending is now in force.
Trouble step(Motion &at, const Intent &active, const Intent *pending, double time, double dt, const Limits &limits, bool &switched);
double travel_facing(const Motion &at, const double target[2], const double watch[2], const Limits &limits, double turn_rate);
