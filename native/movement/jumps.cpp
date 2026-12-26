// Getting ready for a jump and leaving the ground.
#include "movement/player.hpp"

namespace {

// Seconds a runner's foot is down to jump off it: a leg driving the body up is straight sooner than its stride would have it
// leave (as this gait has it at 3-7 m/s).
double jump_contact(double contact) { return std::min(.75*contact, .17); }



}

bool springing(const Gait &gait) { return gait.hops() && !gait.flies(); }

// The hardest it can leave the turf, m/s, off one or two feet.
double spring_speed(const Player &p, int feet)
{
    const bool known = given(p.leap.height); const Leap leap = known ? p.leap : Leap{HOP_HEIGHT, AGILITY, BALANCE, NONE};
    const double *takeoff = TAKEOFF+(feet == 2 ? 0 : 3);
    return (takeoff[0]+(known ? 0 : takeoff[1]))*std::sqrt(2*GRAVITY*jump_height(leap, size(p.velocity()), given(p.top) ? p.top : 9));
}

// How long before it leaves the turf at ``up`` m/s its legs have to start: a dip and a drive, or running a step to come to it.
double jump_lead(const Player &p, double up)
{
    if (!p.strides()) return 0;
    const double speed = size(p.velocity()); const Timing time = timing(speed, p.height, p.gait.style);
    return time.running ? time.period/2 : spring_time(up, 2, p.height, speed);
}

// Its legs get ready for the jump it means to make, which waits until they have pushed it off.
void get_ready(Player &p, double start, double end)
{
    Gait &gait = p.gait; Jump &jump = p.jump; const int down = planted(gait);
    if (!gait.hops() && down) {
        const Moment m = here(p); const double speed = m.speed, stands = stance_left(m), rises = jump.speed/GRAVITY; double step = m.time.period/2, left; bool ready;
        const bool runs = given(stands);
        if (runs) {
            // A leg driving the body up is straight before its stride would have it leave. Only from the start of a contact can it.
            double landed = -FAR;
            for (const Foot &foot : gait.feet) if (foot.planted() && given(foot.landed) && foot.landed) landed = std::max(landed, foot.landed);
            left = jump_contact(stands+start-landed)-(start-landed); ready = start-landed < .05;
        } else {
            // Standing or walking, it dips and springs, as long as that takes.
            left = spring_time(jump.speed, down, p.height, speed); ready = springs_from(m, jump.speed);
            if (speed <= WALKS_IN) step = 0;
        }
        // It leaves off the step that can have it nearest to as high as it means to be when it means to; standing, just when it
        // means to.
        const double most = std::max(1., std::min(spring_speed(p, down), running_spring(m.time)));
        const auto fast = [&](double flies) { return jump.speed*rises/2/flies+GRAVITY*flies/2; };
        const auto best = [&](double flies) { return (flies > 0 ? std::min(most, fast(flies)) : 0)*flies-GRAVITY*flies*flies/2; };
        const double flies = jump.launched_at+rises-start-left;
        // A walker can have its next step come sooner or later, or stop.
        const double then = runs ? flies-step : std::min(flies-std::min(step/STEP_PACE[1], (speed-WALKS_IN)/GATHERS), rises);
        // It waits on this one for as long as that stays under it.
        const bool holds = !runs && step && flies > rises && springs_from(m.to(m.at+TICK*m.velocity), jump.speed);
        // (Not while the last step still pushes it up: it would never dip.)
        if (step && !runs && gait.rise.force > 1.5 && gait.rise.v > 0) ready = false;
        if (ready && !holds && (step ? best(flies) >= best(then)-1e-6 : flies <= rises))
            gait.hop = {!step || flies < rises/2 ? jump.speed : std::min(spring_speed(p, down), fast(flies)), 0, NONE};
    }
    if (end > jump.launched_at) jump.launched_at = end+TICK;
}

// How much longer than usual a runner's next flight has to be, s, for a later contact to end as it means to jump.
double floats(const Player &p, const Moment &m, double start)
{
    if (!p.jump.given() || p.gait.hops() || start >= p.jump.launched_at) return 0;
    const double left = stance_left(m);
    if (!given(left)) return 0;
    const double step = m.time.period/2, contact = m.time.duty*m.time.period, wait = p.jump.launched_at-start-left-(step-contact)-jump_contact(contact);
    const double steps = std::max(0., std::nearbyint(wait/step));
    return (wait-steps*step)/(steps+1);
}

// How much quicker than usual a walker steps, and whether it slows down, for a foot to land under it when it means to spring.
Gathers gathers(const Player &p, const Moment &m, double start)
{
    if (!p.strides() || !p.jump.given() || p.gait.hops() || m.speed <= WALKS_IN || p.gait.airborne() || given(stance_left(m))) return {1, false};
    const double wait = std::max(1e-6, p.jump.launched_at-spring_time(p.jump.speed, 1, p.height, m.speed)-start);
    // On a foot it can spring off, it holds itself there.
    if (springs_from(m, p.jump.speed)) return {1, true};
    // Its next foot down too late, it stops sooner than that to spring off both.
    const double due = std::min(part(BEATS[LEFT]-p.gait.phase), part(BEATS[RIGHT]-p.gait.phase))*m.time.period/STEP_PACE[1];
    if (due > wait) return {STEP_PACE[1], (m.speed-WALKS_IN)/GATHERS < due};
    const double pace = step_pace(m, wait);
    return {std::max(1., pace), pace < 1};
}

// In the air as a look ahead sees a jump.
void loft(Gait &gait, double z, double v, const Hop &hop)
{
    for (Foot &foot : gait.feet) if (foot.planted()) { foot.lift = gait.phase-.1; foot.land = gait.phase+.3; }
    gait.rise = {z, v, 0, NONE}; gait.hop = hop;
}

double push_speed(double capacity, double elevation)
{
    return capacity*(1+PUSH_FLAT*std::cos(elevation));
}

double push_elevation(double capacity, double vertical)
{
    double low = 0, high = 82*PI/180;
    if (vertical > push_speed(capacity, high)*std::sin(high)) return NONE;
    for (int i = 0; i < 40; ++i) {
        const double mid = (low+high)/2;
        if (push_speed(capacity, mid)*std::sin(mid) < vertical) low = mid;
        else high = mid;
    }
    return high;
}

double push_reach(double facing, V2 direction)
{
    const V2 forward = heading(facing);
    const double along = dot(direction, forward), side = dot(direction, rightwards(forward));
    return 1/std::hypot(along/(along >= 0 ? 1 : PUSH_BACK), side);
}

V3 plan_takeoff(double capacity, V2 approach, double facing, double vertical, V2 wanted, double top, int foot, bool runup)
{
    const double *style = TAKEOFF+3*foot;
    capacity *= style[0]+(runup ? style[1]*std::min(1., std::hypot(approach.x, approach.y)/RUNUP) : 0);
    vertical = std::min(vertical, capacity);
    const double elevation = push_elevation(capacity, vertical);
    if (!given(elevation) || vertical <= 0) return {NONE, 0, 0};
    const V2 carried = style[2]*approach;
    V2 change = wanted-carried;
    const double length = std::hypot(change.x, change.y);
    if (length > SPEED_EPSILON) {
        const double most = push_speed(capacity, elevation)*std::cos(elevation)*push_reach(facing, {change.x/length, change.y/length});
        change = std::min(1., most/length)*change;
    }
    V2 air = carried+change;
    const double speed = std::hypot(air.x, air.y);
    if (speed > top) air = {air.x*top/speed, air.y*top/speed};
    return raised(air-approach, vertical);
}

extern "C" double movement_push_speed(double capacity, double elevation) { return push_speed(capacity, elevation); }
extern "C" double movement_push_elevation(double capacity, double vertical) { return push_elevation(capacity, vertical); }
extern "C" double movement_push_reach(double facing, double x, double y) { return push_reach(facing, {x, y}); }
extern "C" void movement_plan_takeoff(double capacity, const V2 &approach, double facing, double vertical, const V2 &wanted, double top,
                                      int foot, bool runup, V3 &out)
{
    out = plan_takeoff(capacity, approach, facing, vertical, wanted, top, foot, runup);
}

double jump_height(const Leap &leap, double approach, double top)
{
    const double s = share(approach/top);
    return leap.height*(1-.20*square(std::max(0., 1-s/.4))-(.40-.15*leap.agility-.10*leap.balance)*square(std::max(0., (s-.4)/.6)));
}

extern "C" double movement_jump_height(double height, double agility, double balance, double approach, double top)
{
    return jump_height({height, agility, balance, 0}, approach, top);
}
