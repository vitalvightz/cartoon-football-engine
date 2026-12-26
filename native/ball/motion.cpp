// The ball through time, with all it meets.
#include "ball/ball.hpp"

// Through the air and nothing else: second-order midpoint steps of place and velocity.
void fly(V3 &at, V3 &velocity, V3 spin, double dt, double when, const World &world)
{
    const double turns = size(spin); const bool windy = world.windy();
    const auto acceleration = [&](V3 v, double t) {
        const V3 u = windy ? v-world.wind_at(t) : v; const double speed = size(u), level = size(flat(u));
        // Sideways push per unit of spin x velocity. Lift coefficient against spin ratio: .20 to .29 at .14 to .34 in the wind tunnel
        // (Asai et al. 2007) and in tracked kicks; within 7% of each point.
        const double lift = speed && turns ? DRAG_SCALE*speed/turns*.32*-std::expm1(-BALL_RADIUS*turns/speed/.15) : 0;
        V3 a = world.density*lift*cross(spin, u)-(world.drag(speed)*speed)*u; a.z -= GRAVITY;
        // Low-spin wake instability: bounded, time-varying transverse force.
        const double wake = world.density*.002*speed*speed*std::exp(-square(turns/5));
        if (level) {
            const V2 aside = (wake*(.65*std::sin(11*t)+.35*std::sin(19*t))/level)*leftwards(flat(u));
            a = a+raised(aside, .5*wake*std::sin(13*t));
        }
        return a;
    };
    const V3 middle = velocity+(dt/2)*acceleration(velocity, when);
    at = at+dt*middle; velocity = velocity+dt*acceleration(middle, when+dt/2);
}

bool step(Ball &ball, const World &world, const Asks &asks, const Collider *zones, int many, std::vector<Event> &events, std::vector<Segment> *path)
{
    const bool whole = ball.fraction == 1; const double tick = ball.ticks+whole; double left = whole ? world.tick : world.tick*(1-ball.fraction);
    ball.ticks = tick;
    const auto partly = [&](double undone) { ball.fraction = share(1-undone/world.tick); return true; };
    const auto happens = [&](Happens kind, double side, double when) -> Event & { return events.push_back({double(kind), side, when, ball.at, -1, 0, {}}), events.back(); };
    for (int i = 0; i < 8; i++) {
        const double now = tick*world.tick-left; Ball end = ball; Hit hit = {NONE, {}, GROUND};
        if (ball.on_turf() && std::abs(ball.velocity.z) < 1e-6) ball.velocity.z = end.velocity.z = 0;
        if (ball.on_turf() && ball.velocity.z < 0) hit = {0, {0, 0, 1}, GROUND};
        else if (ball.on_turf() && ball.velocity.z == 0) { roll(end, left, now, world); hit = impact(ball.at, end.at); }
        else {
            fly(end.at, end.velocity, end.spin, left, now, world); hit = impact(ball.at, end.at);
            // A tiny launch can rise and land within one tick; the chord alone would have it land where it left.
            if (ball.at.z == BALL_RADIUS && ball.velocity.z > 0 && end.on_turf()) {
                const double lands = share(2*ball.velocity.z/(ball.velocity.z-end.velocity.z)); const Hit frame = goal_frame(ball.at, end.at);
                hit = !frame.given() || lands <= frame.share ? Hit{lands, {0, 0, 1}, GROUND} : frame;
            }
        }
        // At one moment: a solid thing before a line or target, and that before a player.
        Leaves over = {NONE, TARGET, NOWHERE}; Meeting met = {FAR, -1, 0, {}};
        if (asks.ends) {
            over = leaves(ball.at, end.at);
            if (const Plane &aim = asks.target; aim.given()) {
                const V2 way = {aim.x, aim.y}; const double from = dot(way, flat(ball.at)), to = dot(way, flat(end.at)), at = (aim.far-from)/(to-from);
                if (to >= aim.far && to > from && at >= 0 && !(at >= over.share)) over = {at, TARGET, NOWHERE};
            }
            if (many) met = first_meeting(ball.at, end.at, now, left, zones, many, asks.cull);
            if (met.given() && !(met.share >= over.share)) over = {met.share, PLAYER_CONTACT, NOWHERE}; else met.which = -1;
        }
        const bool stops = over.given() && !(over.share >= hit.share); const double gone = stops ? over.share : hit.given() ? hit.share : 1;
        const V3 there = ball.at+gone*(end.at-ball.at);
        if (path) path->push_back({now, now+left*gone, ball.at, there});
        if (!stops && !hit.given()) { ball = end; ball.fraction = 1; return true; }
        ball.at = there; ball.velocity = ball.velocity+gone*(end.velocity-ball.velocity); ball.spin = ball.spin+gone*(end.spin-ball.spin);
        left *= 1-gone;
        if (stops) {
            // The chord of a hop within a tick can dip below the pitch (by g dt^2/8 at most); the ball cannot.
            ball.at.z = std::max(ball.at.z, BALL_RADIUS);
            Event &event = happens(over.kind, over.side, tick*world.tick-left);
            if (met.given()) { event.which = met.which; event.along = met.along; event.normal = met.normal; }
            return partly(left);
        }
        const bool turf = hit.kind == GROUND; const double fast = std::max(0., closing(ball, hit.normal, {0, 0, 0}));
        const double keeps = (turf ? world.rebound(std::abs(ball.velocity.z)) : wall_rebound(fast))*world.bounce;      // a post or bar, as the rigid wall of WALL_REBOUND
        if (turf) ball.at.z = BALL_RADIUS;
        strike(ball, {hit.normal, {0, 0, 0}, keeps, turf ? world.grip : .2, FAR});
        if (turf && !keeps) ball.velocity.z = 0;
        happens(hit.kind, NOWHERE, tick*world.tick-left);
        if (left <= 1e-12) { ball.fraction = 1; return true; }
        if (asks.landing && turf) return partly(left);
    }
    return false;
}

static bool still(V3 v) { return !v.x && !v.y && !v.z; }
bool at_rest(const Ball &ball, const World &world)
{
    return ball.on_turf() && still(ball.velocity) && (!world.sliding || !world.friction || (!ball.spin.x && !ball.spin.y));
}

static bool ended(const std::vector<Event> &events) { return !events.empty() && events.back().kind > GOAL_FRAME; }
bool Path::ends() const { return ended(events); }

// The ball so many ticks on, an unfinished one counted, without the players; until it rests or leaves the pitch.
bool forecast(Path &path, const Ball &ball, int steps, const World &world)
{
    path.initial = path.final = ball; path.tick = world.tick; path.segments.clear(); path.events.clear(); Ball &now = path.final;
    for (int i = 0; i < steps && !at_rest(now, world) && !path.ends(); i++) if (!step(now, world, {}, nullptr, 0, path.events, &path.segments)) return false;
    const double from = now.elapsed(world.tick), until = (ball.ticks+steps)*world.tick;
    if (from < until && now.on_turf() && still(now.velocity) && !now.spin.x && !now.spin.y && !path.ends()) path.segments.push_back({from, until, now.at, now.at});
    return true;
}

V3 along(const Ball &initial, const Ball &final, const Segment *segments, int many, double tick, double time)
{
    if (time >= final.elapsed(tick)) return final.at;
    const Segment *last = segments+many, *s = std::lower_bound(segments, last, time, [](const Segment &s, double t) { return s.until < t; });
    while (s < last && !(s->until > s->from)) s++;
    return s < last && s->from <= time ? s->start+((time-s->from)/(s->until-s->from))*(s->end-s->start) : initial.at;
}
V3 Path::at(double time) const { return along(initial, final, segments.data(), int(segments.size()), tick, time); }
