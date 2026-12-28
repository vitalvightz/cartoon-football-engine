// A player's next touch of a ball on the ground: running with it, carrying it on, and presenting a foot to win it.
#include "physics/plans.hpp"

namespace {

constexpr double LEG = .55, OVERLAP = .015;             // how far a leg reaches (ball/controls.py: foot_anchor); how deep a touch is planned
double ground_reach(double height) { const double reach = LEG*height; return std::sqrt(reach*reach-square(reach-BALL_RADIUS)); }
int ticks_in(double time, double dt) { return std::max(1, int(std::ceil(time/dt))); }

struct Spot { V3 centre; double radius; int name; };
// The spheres at both ends of every part of the feet but their studs, which touches are planned from.
struct Feet { Spot spot[2*BONES]; int many = 0; };
Feet feet_of(const Player &p, double time, bool connected)
{
    static thread_local Body body; Feet feet; pose(body, p, time, true, connected, false);
    for (int i = 0; i < body.many; i++) {
        const Rod &r = body.rod[i]; const int name = name_of(i, connected);
        if (zone_in(name) != AT_FOOT || r.radius == STUD_TIP) continue;
        if (!connected) { feet.spot[feet.many++] = {r.centre, r.radius, name}; continue; }
        for (double end : {1., -1.}) feet.spot[feet.many++] = {r.at(end), r.thick(end), name};
    }
    return feet;
}
const Spot *nearest(const Feet &feet, V3 point, int name = -1)
{
    const Spot *best = nullptr; double gap = FAR;
    for (int i = 0; i < feet.many; i++) if (name < 0 || feet.spot[i].name == name) if (const double d = apart(feet.spot[i].centre, point); d < gap) { gap = d; best = feet.spot+i; }
    return best;
}

// Three equally timed segments: position, push, return. Whether that is within its speed and its reach.
bool positioned(Command &c, const Player &p, int limb, V3 approach, V3 contact, double ready, double lasts, double most, double quality)
{
    const V3 path[4] = {{}, approach, contact, {}};
    if (!(lasts > 0) || !(most > 0)) return false;
    for (int i = 0; i < 3; i++) if (!(apart(path[i], path[i+1]) <= most*lasts/3+1e-12)) return false;
    const Standing stance = {raised(p.place(), 0), heading(p.at.facing), p.height, given(p.pose.lean.x) ? p.pose.lean : V2{}, 0, NONE, {}};
    if (!sweep_fits(stance, layout(stance), limb, path, 4, lasts, 0)) return false;
    c = foot_action(limb, path, 4, ready, lasts, most, quality, DRIBBLE_TOUCH);
    return true;
}

// Where a free ball on the ground comes to rest. False: never.
bool ground_rest(Ball ball, const World &world, V3 &at)
{
    if (!world.rolling_decel) return false;
    roll(ball, FAR, 0, world); at = ball.at;
    return true;
}

// Whether a ground ball's own roll passes ``goal`` within the leg's ground reach.
bool rolls_to(const Ball &ball, V2 goal, const World &world, double height)
{
    V3 rest;
    if (size(flat(ball.velocity)) <= 1e-9 || ball.at.z > BALL_RADIUS+1e-8 || !ground_rest(ball, world, rest)) return false;
    const V2 path = flat(rest-ball.at); const double length = size(path); const V2 way = (1/length)*path;
    return size(goal-flat(ball.at)-std::clamp(dot(goal-flat(ball.at), way), 0., length)*way) <= ground_reach(height);
}

// The ball velocity a carrying touch intends: towards ``goal`` at the carrier's pace, but so that the free roll after it ends there. Near the
// goal that is a slowing or stopping touch and past it a drag back. A ball whose own roll ends within reach of the goal needs none.
V3 carry_velocity(const Ball &ball, V3 point, V3 incoming, V2 goal, double pace, const World &world, V2 body, V2 velocity, double brake, double height)
{
    Ball free = ball; free.at = point; free.velocity = incoming; V3 rest;
    if (ground_rest(free, world, rest) && size(flat(rest)-goal) <= ground_reach(height)) return incoming;
    const V2 offset = goal-flat(point), in = flat(incoming); const double distance = size(offset), fast = size(in); const bool there = distance <= 1e-9;
    double speed = there ? 0 : std::min(pace, launch_speed(distance, 0, world)); V2 way = there ? V2{0, 0} : (1/distance)*offset;
    if (speed <= 1e-9 && !there) return raised(speed*way, 0);
    if (there) { if (fast <= 1e-9) return {}; way = (1/fast)*in; }
    // The body must be able to slow with the ball: it may not leave the ball slower than it can itself come down to in the space between
    // them, or it runs into the ball it just braked. Harder stops take several touches as the body slows.
    const double closes = dot(velocity, way), space = std::max(0., dot(flat(point)-body, way)-BALL_RADIUS), floor = std::sqrt(std::max(0., closes*closes-2*brake*space));
    if (speed < floor) speed = std::min(floor, std::max(dot(in, way), speed));
    return raised(speed*way, 0);
}

struct Plan { enum { NOTHING, MOVE, TOUCH } what = NOTHING; Place place = {}; double segment = 0, next = 0; V3 point = {}, wanted = {}; Command command; };

struct Carrying {
    const Play &play; const Player &player; const Limits &own; V2 direction; double quality, delay, nominal, swing_limit; const V2 *goal; double now; Player runner; double mass;
    Place place(V3 point, V3 normal, const Spot &foot) const { return foot_placement(player, now, point, normal, foot.radius, OVERLAP, play.connected); }
    Plan evaluate(double segment) const;
};

// For a contact at the start of the push segment.
Plan Carrying::evaluate(double segment) const
{
    const double dt = play.world.tick, at = now+delay+segment; const bool connected = play.connected; Path path; Plan plan;
    if (!forecast(path, play.ball, ticks_in(delay+segment, dt), play.world)) throw TOO_MANY;
    const V3 point = path.at(std::min(path.end(), at-play.origin)), incoming = raised(flat(path.final.velocity), 0);
    if (point.z > BALL_RADIUS+1e-8) return plan;
    Player future = player; advance(future, now, at, own);
    const Feet feet = feet_of(future, at, connected);
    if (!feet.many) return plan;
    // Fixed horizon: the nominal limb duration after contact, so the target cannot shrink with the trial sweep time.
    Player after = runner; advance(after, now, at+nominal, own);
    V3 wanted = raised(after.velocity(), 0);
    if (goal) {
        const V2 there = ball_goal(player, *goal, std::atan2(direction.y, direction.x), now, flat(point), connected);
        wanted = carry_velocity(path.final, point, incoming, there, size(wanted), play.world, future.place(), future.velocity(), play.limits.brake, player.height);
    }
    // The touch brings the ball to the runner's predicted velocity: a push, a redirection or a brake, whichever way that change points. Which
    // side of the ball the foot must be on, and whether it can get there, follow from it.
    const V3 change = wanted-incoming; const double much = size(change);
    if (much < .05) return plan;
    const V3 normal = (1/much)*change; const Spot foot = *nearest(feet, point);
    if (dot(point-foot.centre, normal) <= 0) { plan.what = Plan::MOVE; plan.place = place(point, normal, foot); return plan; }      // the body must first move so that a foot is behind it
    // How fast the foot goes by itself, as the body runs and turns.
    const double ball_speed = dot(incoming, normal);
    Player later = player; advance(later, now, at+dt, own);
    const double body = dot((1/dt)*(nearest(feet_of(later, at+dt, connected), foot.centre, foot.name)->centre-foot.centre), normal);
    const double swing = std::min(swing_limit, ball_speed+touch_speed(much, mass, BOUNCES)-body);
    const int limb = foot.name%3-1; const double ready = now+delay;
    plan.point = point; plan.wanted = wanted; plan.segment = plan.next = segment;
    if (swing <= 0) {
        // The run alone closes faster than it needs to: present the foot without a swing.
        const V3 still[2] = {}; plan.what = Plan::TOUCH;
        plan.command = foot_action(limb, still, 2, ready, std::max(at-ready+nominal/2, dt), play.limits.top, quality, DRIBBLE_TOUCH);
        return plan;
    }
    // A symmetric push: from just outside the ball as far into it, so that small prediction differences do not have the limb strike it on its way.
    const double depth = 2*OVERLAP; const V3 approach = point-(BALL_RADIUS+foot.radius+OVERLAP)*normal-foot.centre, contact = approach+depth*normal;
    const V2 forward = heading(future.at.facing), right = rightwards(forward);
    const auto local = [&](V3 v) { return V3{dot(flat(v), forward), dot(flat(v), right), v.z}; };
    bool fits = positioned(plan.command, future, limb, local(approach), local(contact), ready, 3*segment, swing_limit, quality);
    // While positioning, the moving and turning body must not carry the limb into the ball before the push.
    for (double share : {.25, .5, .75, 1.}) {
        if (!fits) break;
        static thread_local Body body_then; const double t = ready+share*segment; Player moved = player; advance(moved, now, t, own); moved.command = plan.command;
        const V3 ball_then = path.at(std::min(path.end(), t-play.origin)); pose(body_then, moved, t, true, connected);
        for (int i = 0; i < body_then.many && fits; i++) fits = name_of(i, connected) != foot.name || body_then.rod[i].room(ball_then) >= BALL_RADIUS;
    }
    if (!fits) { plan.what = Plan::MOVE; plan.place = place(point, normal, foot); return plan; }
    plan.what = Plan::TOUCH; plan.next = depth/swing;   // the push fixes its duration at the speed it needs
    return plan;
}

// A ground ball leaving a touch, rolling without slip.
Ball rolling(V3 at, V3 velocity, double elapsed, double dt)
{
    const double ticks = elapsed/dt, whole = std::ceil(ticks-1e-9);
    return {{at.x, at.y, std::max(BALL_RADIUS, at.z)}, velocity, {-velocity.y/BALL_RADIUS, velocity.x/BALL_RADIUS, 0}, std::max(1., whole), whole >= 1 ? share(ticks-whole+1) : 1};
}

}

double touch_speed(double change, double mass, double bounces) { return change*(mass+BALL_MASS)/((1+bounces)*mass); }

Command foot_action(int limb, const V3 *path, int points, double ready, double lasts, double most, double quality, Action action)
{
    Command c = none<Command>();
    c.kind = action == TACKLE_CONTACT ? TACKLE : PLAIN; c.ready_at = ready; c.end_at = ready+lasts; c.lean = {0, 0}; c.crouch = 0;
    c.sweeps[0] = {double(limb), lasts, double(points)}; c.action = action; c.quality = quality; c.most = most;
    std::copy_n(path, points, c.path);
    return c;
}

// Where and which way a body puts its nearest neutral foot on a contact's approach point: facing the ball it goes to, so that it runs there and
// does not side-step. ``normal`` points from the foot to the ball.
Place foot_placement(const Player &player, double now, V3 point, V3 normal, double radius, double overlap, bool connected)
{
    const V2 at = player.place(), look = flat(point)-at, wanted = flat(point-(BALL_RADIUS+radius+overlap)*normal);
    Player p = player; p.at.facing = std::atan2(look.y, look.x); p.command = none<Command>();
    const Feet feet = feet_of(p, now, connected); V2 best = at; double far = FAR;
    for (int i = 0; i < feet.many; i++) { const V2 spot = wanted-(flat(feet.spot[i].centre)-at); if (const double d = size(spot-at); d < far) { far = d; best = spot; } }
    return {clamp_target(best), p.at.facing};
}

// Where the ball lies at its feet once it stands on ``to``: of the two, the one nearer ``near``.
V2 ball_goal(const Player &player, V2 to, double facing, double now, V2 near, bool connected)
{
    Player p = player; p.at = {to.x, to.y, 0, 0, facing}; p.command = none<Command>();
    const Feet feet = feet_of(p, now, connected); const V2 forward = heading(facing); V2 best = to; double gap = FAR;
    for (int i = 0; i < feet.many; i++) { const V2 at = flat(feet.spot[i].centre)+(BALL_RADIUS+feet.spot[i].radius)*forward; if (const double d = size(at-near); d < gap) { gap = d; best = at; } }
    return best;
}

// The run that keeps a foot behind the ball at time ``until``, moving with it. From ``start`` (when a touch leaves the ball so; now if not given)
// it goes to the station behind the ball's forecast and passes it at the ball's velocity then, so it neither runs past the ball nor away from the
// next touch. Before that it keeps the run the touch was planned on.
void follow_ball(Player &p, const Ball &ball, double until, double facing, double start, double origin, const World &world, bool connected)
{
    const double now = given(start) ? start : origin+ball.elapsed(world.tick); Path path;
    if (!forecast(path, ball, ticks_in(until-now, world.tick), world)) throw TOO_MANY;
    const Ball &ahead = path.final; const V2 velocity = flat(ahead.velocity); const double speed = size(velocity);
    static thread_local Body body; pose(body, p, now, true, connected, false); int foot = 0;
    while (zone_in(name_of(foot, connected)) != AT_FOOT) foot++;
    // Between touches the limb, not the body, reaches the ball: trail it by half the leg's ground reach.
    const V2 station = foot_placement(p, now, ahead.at, raised(speed > .05 ? (1/speed)*velocity : heading(facing), 0), body.rod[foot].radius, .5*ground_reach(p.height), connected).at;
    const double expected = origin+ahead.elapsed(world.tick);
    if (!given(start)) return target(p, station, facing, now, 0, false, expected, velocity);
    if (given(p.pending.ready_at)) {
        // Only an intent ready when it was issued can take the active slot; one still waiting out its reaction keeps the other until replanned.
        if (p.pending.ready_at > p.pending.observed_at) return;
        p.active = p.pending;
    }
    p.pending = {station.x, station.y, facing, start, p.active.observed_at, expected, {velocity.x, velocity.y}, {NONE, NONE}, 0};
}

// A carrying touch, if one is needed and can be made. False with ``place`` given: not from the run it is on, but from there.
// The ball is to leave at the carrier's own predicted speed one nominal limb duration on, so it rolls with the player and is not launched or
// attached. The limb goes to just outside the ball, pushes through the planned overlap at the speed the contact solver needs for that, and
// returns, within its swing speed and its reach; what it falls short of stays as speed of the ball.
bool carry_touch(const Play &play, Player &player, const Limits &own, V2 direction, double quality, double delay, double duration, double swing_limit, const V2 *goal, Place &place)
{
    const double now = play.now(), angle = std::atan2(direction.y, direction.x); const V2 masses = mass_range(foot_of(LEFT)); place.at.x = NONE;
    Carrying touch = {play, player, own, direction, quality, delay, duration, swing_limit, goal, now, player, (masses.x+masses.y)/2};
    if (goal) target(touch.runner, *goal, angle, now, 0);
    double segment = duration/3;
    for (int i = 0; i < 6; i++) {
        const Plan plan = touch.evaluate(segment);
        if (plan.what == Plan::NOTHING) return false;
        if (plan.what == Plan::MOVE) { place = plan.place; return false; }
        if (std::abs(plan.next-segment) < play.world.tick/4) {
            player.command = plan.command;
            if (goal) {
                // The touch carries the body's run: from the contact on, it follows the ball as this touch means to leave it.
                const double contact = now+delay+plan.segment;
                follow_ball(player, rolling(plan.point, plan.wanted, contact-play.origin, play.world.tick), plan.command.end_at, angle, contact, play.origin, play.world, play.connected);
            }
            return true;
        }
        segment = plan.next;
        if (3*segment > duration) return false;         // slower than one nominal limb duration allows
    }
    return false;
}

// Whether its planned run meets the ball with its body within ``horizon``.
static bool runs_into(const Play &play, const Player &p, const Limits &own, double horizon)
{
    static thread_local std::vector<Player> players; static thread_local Body body; const double dt = play.world.tick, now = play.now(); const int many = ticks_in(horizon, dt); Path path;
    if (!forecast(path, play.ball, many, play.world)) throw TOO_MANY;
    std::vector<double> times(many); for (int i = 0; i < many; i++) times[i] = now+(i+1)*dt;
    players.resize(many);
    if (const int trouble = movement_advance_many(p, now, times.data(), many, own, players.data())) throw Trouble(trouble);
    for (int i = 0; i < many; i++) {
        const V3 point = path.at(std::min(path.end(), times[i]-play.origin)); pose(body, players[i], times[i], true, play.connected, false);
        for (int k = 0; k < body.many; k++) if (body.rod[k].room(point) < BALL_RADIUS) return true;
    }
    return false;
}

// What a carrier does next: ``running`` with the ball, or towards one it has lost.
void carry_on(const Play &play, int i, V2 direction, V2 goal, double quality, double delay, double duration, bool running, Player &player)
{
    const Limits &own = play.own[i]; const double now = play.now(), angle = std::atan2(direction.y, direction.x); Place place;
    // In control, it runs with the ball, not past it: a foot behind where that will be one touch on.
    if (running) follow_ball(player, play.ball, now+duration, angle, NONE, play.origin, play.world, play.connected);
    else target(player, flat(play.ball.at)-.12*direction, angle, now, delay);
    if (carry_touch(play, player, own, direction, quality, delay, duration, play.limits.top*(.4+.6*quality), &goal, place) || !given(place.at.x)) return;
    // No touch can be made on this run: go to where it can, unless the ball's own roll already ends at the goal (then its slowing down is the
    // brake, and the run stays with it) or that would go through the ball.
    Player placed = player; target(placed, place.at, place.facing, now, delay);
    if (!rolls_to(play.ball, ball_goal(player, goal, angle, now, flat(play.ball.at), play.connected), play.world, player.height) && !runs_into(play, placed, own, duration)) player = placed;
}

extern "C" {

double physics_touch_speed(double change, double mass, double bounces) { return touch_speed(change, mass, bounces); }
int physics_ball_goal(const Player &p, const V2 &to, double facing, double now, const V2 &near, bool connected, V2 &out)
{
    try { out = ball_goal(p, to, facing, now, near, connected); } catch (Trouble trouble) { return trouble; }
    return FINE;
}
int physics_foot_placement(const Player &p, double now, const V3 &point, const V3 &normal, double radius, double overlap, bool connected, Place &out)
{
    try { out = foot_placement(p, now, point, normal, radius, overlap, connected); } catch (Trouble trouble) { return trouble; }
    return FINE;
}

}
