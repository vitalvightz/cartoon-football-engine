// What Python asks of the ball. Everything crosses as rows of doubles, as the structs of ball.hpp lie; a trace leaves its events
// and its path here for Python to copy.
#include "ball/ball.hpp"

static_assert(sizeof(Ball) == 11*8 && sizeof(World) == 50*8 && sizeof(Collider) == 22*8 && sizeof(Event) == 11*8 && sizeof(Segment) == 8*8 && sizeof(Surface) == 9*8);
static thread_local std::vector<Event> events;
static thread_local Path path;

extern "C" {

int ball_events(const Event **out) { *out = events.data(); return int(events.size()); }

bool ball_step(Ball &ball, const World &world, const Plane &target, bool landing, bool ends, bool cull, const Collider *zones, int many)
{
    events.clear();
    return step(ball, world, {target, landing, ends, cull}, zones, many, events);
}

// Until it rests, leaves the pitch, comes to the target or a player, or (``landing``) comes down; for 30 s at the most.
bool ball_trace(Ball &ball, const World &world, const Plane &target, bool landing, const Collider *zones, int many)
{
    events.clear();
    while (ball.elapsed(world.tick) < 30 && !(ball.on_turf() && !dot(ball.velocity, ball.velocity)) && !(events.size() && (events.back().kind > GOAL_FRAME || (landing && events.back().kind == GROUND))))
        if (!step(ball, world, {target, landing}, zones, many, events)) return false;
    return true;
}

int ball_forecast(Ball &ball, const World &world, int steps, const Segment **segments)
{
    if (!forecast(path, ball, steps, world)) return -1;
    ball = path.final; events = path.events; *segments = path.segments.data();
    return int(path.segments.size());
}
void ball_at(const Ball &initial, const Ball &final, const Segment *segments, int many, double tick, double time, V3 &out) { out = along(initial, final, segments, many, tick, time); }

double ball_roll(Ball &ball, const World &world, double dt, double when) { return roll(ball, dt, when, world); }
void ball_fly(Ball &ball, const World &world, double dt, double when) { fly(ball.at, ball.velocity, ball.spin, dt, when, world); }
double ball_rebound(const World &world, double speed) { return world.rebound(speed); }
double ball_launch_speed(const World &world, double distance, double arrival) { return launch_speed(distance, arrival, world); }
void ball_slowed(const World &world, double speed, double decel, double dt, double share, double surface, Slowed &out) { out = slowed(speed, decel, dt, world, share, surface); }
double ball_aim_speed(const World &world, double distance, double direction, double elevation, double height, const V3 &spin) { return aim_speed(distance, direction, elevation, height, spin, world); }
void ball_flight_at(const World &world, double distance, double speed, double elevation, double side, double top, double rise, double direction, V2 &out) { out = flight_at(distance, speed, elevation, side, top, rise, direction, world); }

void ball_strike(Ball &ball, const Surface &surface, double tangential) { strike(ball, surface, tangential); }
void ball_strike_all(Ball &ball, const Surface *surfaces, int many, double tolerance, int most, Solved &out) { out = strike_all(ball, surfaces, many, tolerance, most); }
void ball_answer(Ball &ball, const Surface *surfaces, int many) { answer(ball, surfaces, many); }
double ball_along_bone(const V3 &point, const V3 &centre, const V3 &axis, double taper) { return along_bone(point, centre, axis, taper); }

void ball_first_meeting(const V3 *way, double when, double dt, const Collider *zones, int many, bool cull, double *out)
{
    const Meeting met = first_meeting(way[0], way[1], when, dt, zones, many, cull);
    out[0] = met.share; out[1] = met.which; out[2] = met.along; out[3] = met.normal.x; out[4] = met.normal.y; out[5] = met.normal.z;
}
double ball_sweep(const V3 *way, const V3 &centre, double radius) { return sweep(way[0], way[1], centre, radius); }
// First where, then: a solid thing (its normal, its kind), a goal frame alone (its normal), a line (its kind, its side).
void ball_bounds(const V3 *way, bool approaching, double *out)
{
    const Hit hit = impact(way[0], way[1]), frame = goal_frame(way[0], way[1], approaching); const Leaves over = leaves(way[0], way[1]);
    const double all[] = {hit.share, hit.normal.x, hit.normal.y, hit.normal.z, double(hit.kind), frame.share, frame.normal.x, frame.normal.y, frame.normal.z, over.share, double(over.kind), double(over.side)};
    std::copy(std::begin(all), std::end(all), out);
}
bool ball_scores(const V3 *way, int team) { return scores(way[0], way[1], team); }

}
