// A player moved through time, and what Python calls of it.
#include "movement/player.hpp"
#include <cstring>

namespace {

void must(Trouble trouble) { if (trouble) throw trouble; }

const Intent *swerving(const Player &p, double time) { return given(p.swerves_until) && p.swerve.ready_at <= time && time < p.swerves_until ? &p.swerve : nullptr; }

// Where its legs and the ground take it by ``end``, whatever its balance.
void move(Player &p, double start, double end, const Limits &limits)
{
    if (const Dive dive = p.dive; dive.given() && start < dive.ready_at() && end > dive.launched_at) {
        if (start < dive.launched_at) { p.dive = none<Dive>(); move(p, start, dive.launched_at, limits); p.dive = dive; start = dive.launched_at; }
        if (dive.falls) {
            tumble(p, start, std::min(end, dive.ready_at()));
            if (end < dive.ready_at()) return;
            p.spin = 0;
        } else {
            Motion &at = p.at;
            if (start <= dive.launched_at) { at.vx += dive.push.x; at.vy += dive.push.y; }
            const bool grounded = dive.slides && !dive.slide(); const double flight = grounded ? 0 : std::max(0., std::min(end, dive.landing_at)-start);
            at.x += at.vx*flight; at.y += at.vy*flight;
            const double recovers = std::max(0., std::min(end, dive.ready_at())-std::max(start, grounded ? dive.launched_at : dive.landing_at)), speed = size(p.velocity());
            if (recovers && speed > SPEED_EPSILON) {
                // The same ground braking law for the landing slide, without letting a new target speed up a grounded keeper.
                Limits slides = none<Limits>(); slides.top = limits.top; slides.accel = limits.accel; slides.brake = dive.slides ? dive.slides : limits.brake; slides.coast = 0;
                Intent stops = none<Intent>(); stops.x = at.x; stops.y = at.y;
                const double facing = at.facing;
                at.facing = NONE; must(::move(at, stops, NONE, std::min(recovers, speed/slides.brake), slides)); at.facing = facing;
            }
            if (end <= dive.ready_at()) return;
        }
        p.dive = none<Dive>();
        if (end > dive.ready_at()) move(p, dive.ready_at(), end, limits);
        return;
    }
    if (const Jump jump = p.jump; jump.given() && start < jump.landing_at() && end > jump.launched_at) {
        // Ground movement up to take-off, then free flight: the push is added once, and no cue can change horizontal velocity in
        // the air.
        const double wait = std::max(0., jump.launched_at-start); Motion &at = p.at;
        if (wait) {
            p.jump = none<Jump>(); at.vx -= jump.gave.x; at.vy -= jump.gave.y;
            move(p, start, jump.launched_at, limits);
            p.jump = jump; start = jump.launched_at;
        }
        if (start <= jump.launched_at) {
            if (p.strides()) {
                // Its legs move it along already as they give the push.
                const double carry = std::min(wait/(any(jump.gave) ? 2 : 1), spring_carry(jump.speed, p.height, size(p.velocity()), p.gait.style)); const V2 by = wait*jump.gave+carry*(jump.push-jump.gave);
                at.x += by.x; at.y += by.y;
            }
            at.vx += jump.push.x; at.vy += jump.push.y;
        }
        const double flight = std::min(end, jump.landing_at())-start;
        at.x = std::clamp(at.x+at.vx*flight, 0., 105.); at.y = std::clamp(at.y+at.vy*flight, 0., 68.);
        if (at.x == 0 || at.x == 105) at.vx = 0;
        if (at.y == 0 || at.y == 68) at.vy = 0;
        if (end > jump.landing_at()) move(p, jump.landing_at(), end, limits);
        return;
    }
    Question q = {p.at, start, end, 1/240., p.active, p.pending, limits}; bool switched = false;
    const bool rounds = given(p.swerves_until) && start < p.swerves_until;
    if (rounds) {
        // Out of something's way first; what it was about waits.
        if (p.swerve.ready_at <= start) q.active = p.swerve;
        q.pending = none<Intent>();
    }
    must(run(q, [&](const Tick &row) { p.at = row.at; switched = row.switched; return true; }));
    if (rounds) switched = given(p.pending.ready_at) && p.pending.ready_at <= end;
    if (switched) { p.active = p.pending; p.pending = none<Intent>(); }
}

// Moved a tick as it springs: its legs, driving it up, also give its jump's push along the turf, spread over what is left of
// the drive.
void drive(Player &p, double start, double end, double trusts, const Limits &limits)
{
    Jump jump = p.jump; const double load = p.load(), dt = end-start; const V2 left = jump.push-jump.gave; const double far = size(left); V2 adds = {0, 0};
    // (It may leave a little sooner than it means to.)
    if (far && load > 1) adds = std::min({1., dt/std::max(dt, (SPRUNG*p.gait.hop.speed-p.gait.rise.v)/((load-1)*GRAVITY)), trusts*load*GRAVITY*dt/far})*left;
    // What it does on the turf goes on as if it had not been pushed.
    p.at = {p.at.x-jump.went.x, p.at.y-jump.went.y, p.at.vx-jump.gave.x, p.at.vy-jump.gave.y, p.at.facing};
    p.jump.push = p.jump.went = p.jump.gave = {0, 0};
    move(p, start, end, limits);
    jump.went = jump.went+dt*(jump.gave+.5*adds); jump.gave = jump.gave+adds; p.jump = jump;
    p.at = {p.at.x+jump.went.x, p.at.y+jump.went.y, p.at.vx+jump.gave.x, p.at.vy+jump.gave.y, p.at.facing};
}

void slow_to(Limits &l, double speed) { for (double *v : {&l.top, &l.side_speed, &l.back_speed}) if (given(*v)) *v = std::min(*v, speed); }

// A live tick of a body on its own legs: the feet push only as hard as they press on the turf. (A longer look ahead uses the
// stride's average, one body weight.)
void live(Player &p, double start, double end, Limits limits)
{
    if (p.jump.given() && start <= p.jump.launched_at && !p.gait.flies()) get_ready(p, start, end);
    Player was = p; const Moment m = here(was); const double dt = end-start, load = was.load();
    limits.load = load; limits.coast = m.speed ? std::max(0., (.5-m.time.duty)*m.time.period) : 0;
    double trusts = was.trusts();
    for (const Foot &foot : was.gait.feet) if (slipping(foot) && start-foot.slip_since > was.latency()) trusts = std::min(trusts, holds(was, foot));
    double *pushes[] = {&limits.accel, &limits.brake, &limits.lateral_accel};
    for (double *v : pushes) if (given(*v)) *v = std::min(*v, trusts*GRAVITY);
    limits.stops = std::min(STOPS, trusts)*GRAVITY;
    limits.brake_taper = NONE;                          // how hard it brakes at any speed is up to its legs and where they stand
    const Intent *round = swerving(was, start);
    // Going round something it goes no faster than it means to.
    if (round && given(round->arrival[0]) ) slow_to(limits, size(V2{round->arrival[0], round->arrival[1]}));
    Limits strides = limits; strides.load = 1; strides.coast = 0;
    // Leaning into a body, the feet push harder than they run.
    if (was.leant_on()) for (double *v : pushes) if (given(*v)) *v = std::max(*v, std::min(was.bracing(), trusts*GRAVITY));
    const bool stands = !was.dive.given() && !was.airborne(start);
    if (stands) {
        // Its hips knocked low, it slows until its legs can raise them.
        double slower = rising_speed(m);
        // Coming to a jump too early for its feet, a walker holds back.
        if (gathers(was, m, start).slows) { const double eased = m.speed-GATHERS*dt; slower = given(slower) ? std::min(slower, eased) : eased; }
        if (given(slower) && slower < std::min(limits.top, m.speed)) slow_to(limits, slower);
    }
    if (load) {
        // A leg already giving all it has to hold the body up has nothing left to drive it along with. (Braking and landing legs
        // bear more.)
        if (!given(limits.lateral_accel) || !limits.lateral_accel) limits.lateral_accel = limits.accel;
        limits.accel = std::max(1e-9, std::min(limits.accel, std::sqrt(std::max(0., square(LEG_FORCE)-load*load))*GRAVITY/load));
    }
    if (was.jump.given() && springing(was.gait)) drive(p, start, end, trusts, limits); else move(p, start, end, limits);
    V2 wants = {NONE, NONE};
    if (!was.dive.given() && !was.jump.given() && dt > 0) {
        // What it means to do by its next step sets where its feet go; where they stand is all the push it has. (An order that
        // comes into force within the tick sets them from the next.)
        const Intent &to = round ? *round : p.active.ready_at <= start ? p.active : was.active; Motion meant = was.at; bool switched;
        must(step(meant, to, nullptr, start, STEP_TIME, strides, switched));
        wants = (1/STEP_TIME)*(V2{meant.vx, meant.vy}-was.velocity());
        shove_on(was, p, dt); shift_weight(was, p, dt); push_off(was, m, p, dt);
    }
    double heading = NONE;
    if (stands) {
        // It turns over its boots, and steps round to where it means to face.
        const Intent &to = given(was.swerves_until) && start < was.swerves_until ? was.swerve : p.active; double wanted = p.at.facing;
        heading = given(to.watch[0]) ? travel_facing(p.at, &to.x, to.watch, limits, given(limits.turn_rate) ? limits.turn_rate : turning_rate(size(p.velocity()), limits)) : to.facing;
        const double turns = given(wants.x) ? turns_with_travel(was, to, heading, wants) : NONE;
        if (given(turns)) heading = turns;
        if ((was.side_on || given(turns)) && dt > 0) {
            const double most = turning_rate(m.speed, limits)*dt;
            heading += was.side_on; wanted = wrapped(was.at.facing+std::clamp(wrapped(heading-was.at.facing), -most, most));
        }
        p.at.facing = turned_over(m, wanted, dt);
    }
    if (was.sway.given() || was.spin) turn_on(was, p, dt);
    if (was.sway.given()) brace(was, m, p, start, dt);
    slip(was, p, start, dt);
    stride(was, p, start, end, heading, wants);
}

}

void advance(Player &p, double start, double end, const Limits &limits)
{
    if (p.rises() && end-start <= TICK) live(p, start, end, limits);
    else {
        const Player was = p;
        move(p, start, end, limits); stride(was, p, start, end);
        if (p.strides() && p.airborne(end)) {
            // From the turf it is to leave as it means to; in the air it flies on as it is.
            const bool flew = was.airborne(start) && was.rises(); const double from = flew ? start : p.jump.launched_at, z = flew ? was.gait.rise.z : 0, v = flew ? was.gait.rise.v : p.jump.speed, t = end-from;
            const double high = z+v*t-GRAVITY*t*t/2;
            loft(p.gait, flew ? high : std::max(0., high), v-GRAVITY*t, {p.jump.speed, 0, p.jump.launched_at});
        }
    }
    // Landed and ready for the next, a jump is over.
    if (p.jump.given() && end >= p.jump.ready_at()) { p.jump = none<Jump>(); mix(p.luck); }
}

namespace {

// What went wrong, if anything did; ``out`` is the player after ``act``.
template<class Act> int after(const Player &p, Player &out, Act act)
{
    out = p;
    try { act(out); } catch (Trouble trouble) { return trouble; }
    return FINE;
}

}

extern "C" {

int movement_advance(const Player &p, double start, double end, const Limits &limits, Player &out) { return after(p, out, [&](Player &q) { advance(q, start, end, limits); }); }

// The player at each of ``times``, one after another. In one pass over the ticks between them if it can: ``advance`` takes whole
// ticks and then one shorter, so each is the one before it on the clock and that same last tick.
int movement_advance_many(const Player &p, double start, const double *times, int many, const Limits &limits, Player *out)
{
    const double dt = 1/240., first = std::floor(start/dt); const bool runs = !p.dive.given() && !p.jump.given() && !given(p.swerves_until); Player on = p; double at = start; int ticks = 0;
    for (int i = 0; i < many; i++) {
        const int whole = std::max(0, int(std::ceil(times[i]/dt)-first-1));
        const int trouble = after(p, out[i], [&](Player &q) {
            if (!runs || (p.rises() && times[i]-start <= TICK)) return advance(q, start, times[i], limits);
            for (; ticks < whole; ticks++) if (const double to = std::max(start, (first+ticks+1)*dt); to > at) { move(on, at, to, limits); at = to; }
            q = on;
            if (times[i] > at) move(q, at, times[i], limits);
            stride(p, q, start, times[i]);
        });
        if (trouble) return trouble;
    }
    return FINE;
}

int movement_pushed(const Player &p, const Push *pushes, int many, double time, double dt, const Caught *caught, int legs, Player &out)
{
    return after(p, out, [&](Player &q) { push(q, pushes, many, time, dt, caught, legs); });
}
int movement_fall(const Player &p, double x, double y, double time, double over, Player &out)
{
    return after(p, out, [&](Player &q) { fall(q, {x, y}, time, over); });
}
int movement_throw_arms(const Player &p, double start, double end, Player &out)
{
    return after(p, out, [&](Player &q) { throw_arms(p, q, start, end); });
}

double movement_imbalance(const Player &p) { return imbalance(p); }
double movement_balance_limit(const Player &p, double x, double y) { const Moment m = here(p); return balance_limit(p, p.strides() ? &m : nullptr, {x, y}); }
double movement_jump_lead(const Player &p, double up) { return jump_lead(p, up); }
double movement_turf_grip(double x, double y, double grip, double uneven, double pitch) { return turf_grip({x, y}, grip, uneven, pitch); }
double movement_mix(std::uint64_t &seed) { return mix(seed); }
int movement_size() { return sizeof(Player); }

}
