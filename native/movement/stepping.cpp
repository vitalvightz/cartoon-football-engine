#include "movement/stepping.hpp"
#include "constants.hpp"
#include <algorithm>
#include <limits>

namespace {

constexpr double TAU = 6.283185307179586, LENGTH = 105., WIDTH = 68., NONE = std::numeric_limits<double>::quiet_NaN();

double size(double x, double y) { return std::sqrt(x*x+y*y); }
double square(double v) { return v*v; }
double raised(double v, double power) { return power == 2. ? v*v : std::pow(v, power); }

// An angle as -pi to pi; nearly every one is within a turn of that already.
double wrapped(double angle)
{
    if (angle > TAU/2) angle -= TAU;
    else if (angle < -TAU/2) angle += TAU;
    return std::abs(angle) <= TAU/2 ? angle : std::remainder(angle, TAU);
}

double braking(double speed, const Limits &l)
{
    return given(l.brake_taper) ? l.brake*(1-l.brake_taper*square(std::min(1., speed/l.top))) : l.brake;
}

// End-of-tick speed v that still arrives when braking fades with speed: D(v) + v*dt/2 = room,
// D the distance to brake from v to ``passing`` at brake*(1-taper*(v/top)^2).
double tapered_speed(double room, double passing, double dt, const Limits &l)
{
    const double taper = l.brake_taper, top = l.top, sq = top*top;
    const double start = 1-taper*std::min(1., passing*passing/sq), scale = 2*taper*l.brake/sq;
    auto excess = [&](double v) { return std::log(start/(1-taper*v*v/sq))/scale+v*dt/2-room; };
    // Braking never holds more than ``brake`` nor less than brake*(1-taper): with this much room it can run flat out.
    if (room >= (top*top-passing*passing)/(2*l.brake*(1-taper))+top*dt/2) return top;
    if (excess(0.) >= 0) return 0.;
    // From an upper bound; the function is convex, so Newton steps come down to the root without passing it.
    double v = std::min(top, std::sqrt(std::max(0., sq/taper*(1-start*std::exp(-scale*room)))));
    for (int i = 0; i < 6; i++) {
        const double error = excess(v);
        if (error <= 0) break;
        v = std::max(0., v-error/(v/(l.brake*(1-taper*v*v/sq))+dt/2));
    }
    return v;
}

// Move for ``dt`` from one velocity to another, kept on the pitch.
void coast(Motion &at, double dt, double vx, double vy)
{
    if (size(vx, vy) < SPEED_EPSILON) vx = vy = 0.;
    at.x = std::clamp(at.x+(at.vx+vx)*dt/2, 0., LENGTH);
    at.y = std::clamp(at.y+(at.vy+vy)*dt/2, 0., WIDTH);
    if ((at.x == 0 && vx < 0) || (at.x == LENGTH && vx > 0)) vx = 0.;
    if ((at.y == 0 && vy < 0) || (at.y == WIDTH && vy > 0)) vy = 0.;
    at.vx = vx; at.vy = vy;
}

double cover_time(double distance, double cap, double accel, double start)
{
    start = std::clamp(start, 0., cap);
    const double ramp = (cap*cap-start*start)/(2*accel);
    return distance <= ramp ? (std::sqrt(start*start+2*accel*distance)-start)/accel : (cap-start)/accel+(distance-ramp)/cap;
}

double turning_rate(double speed, const Limits &l)
{
    if (!given(l.turn_rate)) return (speed < 1 ? 360 : speed < 4 ? 270 : 180)*TAU/360;
    return given(l.turn_slow) ? l.turn_rate/(1+l.turn_slow*std::pow(std::min(1., speed/l.top), 1.35)) : l.turn_rate;
}

}

double travel_facing(const Motion &at, const double target[2], const double watch[2], const Limits &l, double rate)
{
    const double dx = target[0]-at.x, dy = target[1]-at.y, distance = size(dx, dy), wx = watch[0]-at.x, wy = watch[1]-at.y;
    const bool looks = size(wx, wy) > SPEED_EPSILON;      // (false with nothing to watch)
    if (distance <= SPEED_EPSILON) return looks ? std::atan2(wy, wx) : at.facing;
    const double run = std::atan2(dy, dx);
    if (!looks) return run;
    const double look = std::atan2(wy, wx), far = size(wx, wy), along = (at.vx*dx+at.vy*dy)/distance;
    const double ahead = (dx*wx+dy*wy)/(distance*far), across = (dx*wy-dy*wx)/(distance*far);
    const double cap = std::min(l.top, 1/size(ahead/(ahead >= 0 ? l.top : l.back_speed), across/l.side_speed));
    const double gain = l.accel/size(ahead/(ahead >= 0 ? 1. : BACK_ACCEL_SHARE), across);
    const double watching = std::abs(wrapped(look-at.facing))/rate+cover_time(distance, cap, gain, along);
    const double running = std::abs(wrapped(run-at.facing))/rate+cover_time(distance, l.top, l.accel, along);
    return watching <= running+MONITOR_MARGIN ? look : run;
}

Trouble move(Motion &at, const Intent &to, double remaining, double dt, const Limits &l)
{
    const double top = l.top;
    double accel = l.accel;
    const double load = given(l.load) ? l.load : 1.;
    if (!std::isfinite(at.x+at.y+at.vx+at.vy+to.x+to.y+top+accel+l.brake+dt) || !(top > 0 && accel > 0 && l.brake > 0 && dt > 0)) return BAD_STATE;
    if (given(l.brake_taper) && !(l.brake_taper > 0 && l.brake_taper < 1)) return BAD_STATE;
    if (size(at.vx, at.vy) < SPEED_EPSILON) at.vx = at.vy = 0.;
    const double vx = at.vx, vy = at.vy, ax = to.arrival[0], ay = to.arrival[1], passing = given(ax) ? size(ax, ay) : 0.;
    double dx = to.x-at.x, dy = to.y-at.y, distance = size(dx, dy), speed;
    if (passing > 0 && dx*ax+dy*ay <= passing*passing*dt) {
        // At or past the target: on with the arrival velocity.
        dx = ax*dt; dy = ay*dt; distance = size(dx, dy);
        speed = std::min(top, passing);
    } else {
        // This tick's travel on its average velocity, and the braking distance from its end speed, fill the distance.
        const double closing = distance > 0 ? std::max(0., (vx*dx+vy*dy)/distance) : 0., room = distance-closing*(dt/2+l.coast);
        auto held = [&](double brake, double late) {
            const double rest = room+passing*passing/(2*brake);
            return rest > 0 ? brake*(std::sqrt(late*late+2*rest/brake)-late) : 0.;
        };
        speed = std::min(top, given(l.brake_taper) ? tapered_speed(room, passing, dt, l) : held(l.brake, dt/2));
        // A step goes by before a foot is where it can slow it.
        if (given(l.stops) && l.stops < l.brake) speed = std::min(speed, held(l.stops, passing > 0 ? dt/2 : STEP_TIME));
        if (!(passing > 0)) speed = std::min(speed, distance/dt);
        // When expected, not early: ends at the arrival speed after ``remaining``.
        if (given(remaining) && remaining > dt) speed = std::min(speed, std::max(0., 2*distance/remaining-passing));
    }
    if (given(at.facing) || given(l.side_speed) || given(l.back_speed)) {
        if (!std::isfinite(at.facing) || !(l.side_speed > 0 && l.side_speed <= top && l.back_speed > 0 && l.back_speed <= top)) return BAD_DIRECTION_LIMITS;
        if (distance > 0) {
            const double c = std::cos(at.facing), s = std::sin(at.facing), forward = (dx*c+dy*s)/distance, lateral = (dx*s-dy*c)/distance;
            speed = std::min(speed, 1/size(forward/(forward >= 0 ? top : l.back_speed), lateral/l.side_speed));
            accel /= size(forward/(forward >= 0 ? 1. : BACK_ACCEL_SHARE), lateral);
        }
    }
    if (load <= 0) { coast(at, dt, vx, vy); return FINE; }      // in the air
    double dvx = (distance > 0 ? dx/distance*speed : 0.)-vx, dvy = (distance > 0 ? dy/distance*speed : 0.)-vy, required;
    const double current = size(vx, vy);
    if (current > 0) {
        double along = (vx*dvx+vy*dvy)/current, lateral = (vx*dvy-vy*dvx)/current;
        if (along < -current && std::abs(lateral) <= SPEED_EPSILON) {
            const double stop = current/(load*braking(current, l));
            if (stop < dt) {
                // Straight back the way it came: to rest first, then off again.
                at = {std::clamp(at.x+vx*stop/2, 0., LENGTH), std::clamp(at.y+vy*stop/2, 0., WIDTH), 0., 0., at.facing};
                Limits after = l;
                after.accel = accel;
                return move(at, to, given(remaining) ? remaining-stop : NONE, dt-stop, after);
            }
        }
        if (along > 0 && given(l.falloff)) {
            // Propulsive force falls as speed approaches the player's maximum.
            const double gain = load*accel*std::max(0., 1-raised(current/top, l.falloff))*dt;
            if (along > gain) {
                lateral *= (current+gain)/(current+along);      // turns only as far as the way it means to go
                along = gain;
                dvx = (along*vx-lateral*vy)/current; dvy = (along*vy+lateral*vx)/current;
            }
        }
        // Tapered braking rises as the player slows: taken at the tick's middle speed.
        const double limit = along < 0 ? std::min(load*braking(std::max(0., current-load*braking(current, l)*dt/2), l), current/dt) : load*accel;
        const double aside = given(l.lateral_accel) && l.lateral_accel != 0 ? l.lateral_accel : accel;
        required = size(along/limit, lateral/(load*aside));
    } else required = size(dvx, dvy)/(load*accel);
    const double share = required > dt ? dt/required : 1.;
    coast(at, dt, vx+dvx*share, vy+dvy*share);
    return FINE;
}

Trouble step(Motion &at, const Intent &active, const Intent *pending, double time, double dt, const Limits &l, bool &switched)
{
    if (!std::isfinite(time+dt) || !(dt > 0) || !(active.ready_at <= time+1e-12)) return BAD_STEP;
    if (pending && pending->observed_at < active.observed_at) return STALE_PENDING;
    const double waiting = pending ? std::clamp(pending->ready_at-time, 0., dt) : dt;
    for (const Intent *to : {&active, pending}) {
        const double lasts = to == &active ? waiting : dt-waiting, from = to == &active ? time : time+waiting;
        if (!(lasts > 0)) continue;
        const double speed = size(at.vx, at.vy);
        if (const Trouble trouble = move(at, *to, to->expected_at-from, lasts, l)) return trouble;
        const double rate = turning_rate(speed, l);
        const double heading = given(to->watch[0]) ? travel_facing(at, &to->x, to->watch, l, rate) : to->facing;
        if (!std::isfinite(at.facing+heading+rate) || rate < 0) return BAD_TURN;
        at.facing = wrapped(at.facing+std::clamp(wrapped(heading-at.facing), -rate*lasts, rate*lasts));
    }
    switched = pending && pending->ready_at <= time+dt;
    return FINE;
}

// What Python calls. ``Question`` is a row of doubles there.
struct Question { Motion at; double time, until, dt; Intent active, pending; Limits limits; };
struct Row { double time; Motion at; double switched; };

namespace {

// Tick by tick on the grid of ``dt`` from ``time`` to ``until``; ``each`` sees every row and may stop it.
template<class Each> Trouble run(const Question &q, Each each)
{
    Motion at = q.at;
    const Intent *active = &q.active, *pending = given(q.pending.ready_at) ? &q.pending : nullptr;
    const double first = std::floor(q.time/q.dt), steps = std::ceil(q.until/q.dt)-first;
    bool on_pending = false;
    for (int i = 0; i < steps; i++) {
        const double from = std::max(q.time, (first+i)*q.dt), to = std::min(q.until, (first+i+1)*q.dt);
        if (!(to > from)) continue;
        bool switched = false;
        if (const Trouble trouble = step(at, *active, pending, from, to-from, q.limits, switched)) return trouble;
        if (switched) { active = pending; pending = nullptr; on_pending = true; }
        if (!each(Row{to, at, double(on_pending)})) break;
    }
    return FINE;
}

}

extern "C" {

// One step from ``time`` to ``until``.
int movement_step(const Question *q, Row *out)
{
    bool switched = false;
    out->at = q->at;
    const Trouble trouble = step(out->at, q->active, given(q->pending.ready_at) ? &q->pending : nullptr, q->time, q->dt, q->limits, switched);
    out->time = q->until; out->switched = switched;
    return trouble;
}

// Towards the active target for ``dt``, with ``until`` the time it has left, whatever it has been told.
int movement_move(const Question *q, Row *out)
{
    out->at = q->at;
    return move(out->at, q->active, q->until, q->dt, q->limits);
}

// Every row to ``out`` (all), or only the last. ``rows``: how many; those before any trouble count.
int movement_run(const Question *q, int all, Row *out, int *rows)
{
    int n = 0;
    const Trouble trouble = run(*q, [&](const Row &row) { out[all ? n : 0] = row; n++; return true; });
    *rows = all ? n : std::min(n, 1);
    return trouble;
}

// When it first comes within ``radius`` of a point, between ticks too; NaN if it does not. Stops there.
int movement_arrival(const Question *q, double x, double y, double radius, Row *last, double *when)
{
    double before = q->time, px = q->at.x-x, py = q->at.y-y;
    *when = size(px, py) <= radius ? before : NONE;
    *last = {q->time, q->at, 0.};
    if (given(*when)) return FINE;
    return run(*q, [&](const Row &row) {
        const double dx = row.at.x-x, dy = row.at.y-y, vx = dx-px, vy = dy-py;
        const double a = vx*vx+vy*vy, b = px*vx+py*vy, inside = b*b-a*(px*px+py*py-radius*radius);
        if (a > 0 && inside >= 0) {
            const double share = (-b-std::sqrt(inside))/a;
            if (share >= 0 && share <= 1) { *when = before+(row.time-before)*share; return false; }
        }
        before = row.time; px = dx; py = dy; *last = row;
        return true;
    });
}

double movement_facing(const Question *q, double turn_rate)
{
    return travel_facing(q->at, &q->active.x, q->active.watch, q->limits, turn_rate);
}

}
