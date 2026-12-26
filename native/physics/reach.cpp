#include "physics/plans.hpp"
#include <tuple>

V2 clamp_target(V2 point) { return {std::clamp(point.x, 0., 105.), std::clamp(point.y, 0., 68.)}; }

// The steering forecast examines the same poses as movement_advance_many,
// with the ball sampled on its own clock. It only needs a yes or no.
extern "C" int physics_runs_into(const Player &p, const Limits &limits, double start, const double *times, const V3 *points,
                                int many, bool connected, int &hit)
{
    static thread_local std::vector<Player> players;
    players.resize(many);
    if (const int trouble = movement_advance_many(p, start, times, many, limits, players.data())) return trouble;
    Body body; hit = 0;
    try {
        for (int i = 0; i < many; i++) {
            pose(body, players[i], times[i], true, connected, false);
            for (int j = 0; j < body.many; j++) {
                const Rod &r = body.rod[j];
                const double s = connected ? along_bone(points[i], r.centre, r.axis, r.taper) : 0;
                const double room = apart(points[i], r.at(s))-r.thick(s);
                // Near tangency, keep Python's math.dist rounding and strict comparison.
                if (std::abs(room-BALL_RADIUS) <= 1e-12) { hit = -1; return FINE; }
                if (room < BALL_RADIUS) { hit = 1; return FINE; }
            }
        }
    } catch (Trouble trouble) { return trouble; }
    return FINE;
}

void target(Player &p, V2 xy, double facing, double time, double delay, bool yields)
{
    const Intent &old = given(p.pending.ready_at) ? p.pending : p.active;
    if (std::abs(std::remainder(facing-old.facing, TAU)) <= .5*PI/180) facing = old.facing;
    if (xy.x == old.x && xy.y == old.y && facing == old.facing && !given(old.expected_at) &&
        !given(old.arrival[0]) && !given(old.watch[0]) && yields == bool(old.yields)) return;
    if (!std::isfinite(time+delay) || delay < 0 || !std::isfinite(xy.x+xy.y+facing)) throw BAD_STEP;
    p.pending = {xy.x, xy.y, facing, time+delay, time, NONE, {NONE, NONE}, {NONE, NONE}, double(yields)};
}

namespace {

bool legal(Zone zone) { return zone == AT_FOOT || zone == AT_THIGH || zone == AT_CHEST || zone == AT_HEAD; }

struct Approach { double gap, time; Player player; };

Approach reach(const Ball &ball, const Path *path, const Player &player, double delay, double origin, double dt, int most,
               const Limits &limits, double jump_speed, bool face_launch, bool prune, bool bounded, bool connected)
{
    const double elapsed = ball.elapsed(dt), now = origin+elapsed;
    const V2 position = player.place();
    Body oriented_body, future_body;
    const auto target_at = [&](V3 point) {
        const V2 look = flat(face_launch ? ball.at : point)-position;
        const double facing = std::atan2(look.y, look.x);
        Player p = player;
        p.command = none<Command>(); p.at.facing = facing;
        pose(oriented_body, p, now, true, connected);
        double nearest = FAR;
        V3 at = point;
        for (int i = 0; i < oriented_body.many; ++i) if (legal(zone_in(name_of(i, connected)))) {
            const V3 centre = oriented_body.rod[i].nearest(point);
            const double gap = apart(centre, point);
            if (gap < nearest) { nearest = gap; at = centre; }
        }
        p.at.facing = player.at.facing;
        target(p, clamp_target(flat(point)-(flat(at)-position)), facing, now, delay);
        return p;
    };
    Approach best = {FAR, now, target_at(ball.at)};
    if (!path) {
        best.gap = size(position-flat(ball.at));
        return best;
    }
    const double end = path->end();
    std::vector<double> times;
    for (int step = 60; step <= most && elapsed+step*dt < end; step += 60) times.push_back(elapsed+step*dt);
    if (end > elapsed) times.push_back(end);
    double nearest = NONE, nearest_distance = FAR;
    for (int step = 0; step <= most && elapsed+step*dt <= end; step += 6) {
        const double time = elapsed+step*dt, distance = size(flat(path->at(time))-position);
        if (distance < nearest_distance) { nearest = time; nearest_distance = distance; }
    }
    if (given(nearest)) {
        const auto place = std::lower_bound(times.begin(), times.end(), nearest);
        if (place == times.end() || *place != nearest) times.insert(place, nearest);
    }
    const double speed = size(player.velocity()), top = std::max(limits.top, speed);
    const double rate = std::max({limits.accel, limits.brake, given(limits.lateral_accel) ? limits.lateral_accel : 0});
    for (double time : times) {
        const double tau = time-elapsed, at = origin+time;
        const bool passive = tau < delay;
        const V3 point = path->at(time);
        if ((prune || bounded)) {
            const double distance = size(position-flat(point));
            if (prune && distance > top*tau+3.6) continue;
            if (bounded && distance > std::min(speed*tau+.5*rate*tau*tau, top*tau)+1.5) continue;
        }
        Player proposed = passive ? player : target_at(point), future = proposed;
        advance(future, now, at, limits);
        const auto separation = [&](const Player &p) {
            pose(future_body, p, at, true, connected);
            double gap = FAR;
            for (int i = 0; i < future_body.many; ++i) if (legal(zone_in(name_of(i, connected))))
                gap = std::min(gap, future_body.rod[i].room(point)-BALL_RADIUS);
            return gap;
        };
        double gap = separation(future);
        const bool leap = given(player.leap.height), can_jump = given(jump_speed) && jump_speed != 0;
        if (gap > 0 && !passive && (can_jump || leap)) {
            const double rise = point.z-future_body.rod[0].centre.z;
            const double capacity = leap ? std::sqrt(2*GRAVITY*std::max(0., jump_height(player.leap, size(future.velocity()), limits.top))) : jump_speed;
            const Player ground = proposed;
            for (int foot : {0, 1}) {
                Jump jump = takeoff_jump(ground, now, at, rise, capacity, foot, limits, limits.top, !leap);
                if (!jump.given() || jump.launched_at < now+delay+jump_lead(player, jump.speed) ||
                    (player.jump.given() && jump.launched_at < player.jump.ready_at())) continue;
                jump.recovery = leap ? player.leap.recovery : .25;
                Player candidate = ground;
                candidate.jump = jump; future = candidate; advance(future, now, at, limits);
                const double airborne = separation(future);
                if (airborne < gap) { proposed = candidate; gap = airborne; }
            }
        }
        if (gap < best.gap) best = {gap, at, proposed};
        if (gap <= 0) break;
    }
    return best;
}

const Intent &cue(const Player &p) { return given(p.pending.ready_at) ? p.pending : p.active; }

} // namespace

void pursue(Play &play, const Candidate *candidates, int most, bool teams, int receiver)
{
    const Ball &ball = play.ball;
    const double dt = play.world.tick, now = play.now();
    const bool moving = dot(ball.velocity, ball.velocity) != 0 || !ball.on_turf() || any(flat(ball.spin));
    Path forecasted;
    if (moving && !forecast(forecasted, ball, most, play.world)) throw TOO_MANY;
    const Path *path = moving ? &forecasted : nullptr;
    std::vector<int> order, sides;
    std::vector<Approach> plans(play.many());
    for (int i = 0; i < play.many(); ++i) if (given(candidates[i].order)) order.push_back(i);
    std::sort(order.begin(), order.end(), [&](int a, int b) { return candidates[a].order < candidates[b].order; });
    for (int i : order) {
        const Candidate &c = candidates[i];
        const Player &p = play.players[i];
        Approach plan = reach(ball, path, p, c.delay, play.origin, dt, most, play.own[i], c.jump_speed, teams && moving, teams, false, play.connected);
        if (!teams) {
            receive(play, i, plan.player, c.delay, c.miss);
            play.players[i] = plan.player;
            continue;
        }
        if (!path) {
            const double horizon = now+most*dt;
            const Player &chosen = plan.player;
            Player future = chosen;
            advance(future, now, horizon, play.own[i]);
            const Intent &intent = cue(chosen);
            const V2 point = {intent.x, intent.y};
            plan.gap = size(future.place()-point);
            Tick last;
            double arrives;
            const Trouble trouble = arrival({chosen.at, now, horizon, dt, chosen.active, chosen.pending, play.limits}, point, .01, last, arrives);
            if (trouble) throw trouble;
            plan.time = given(arrives) ? arrives : horizon;
            if (given(arrives)) plan.gap = 0;
        }
        plans[i] = plan;
        if (std::find(sides.begin(), sides.end(), int(c.team)) == sides.end()) sides.push_back(int(c.team));
    }
    if (!teams) return;

    std::vector<char> selected(play.many(), 0);
    if (receiver >= 0) selected[receiver] = true;
    const auto priority = [&](int i) {
        const Approach &plan = plans[i];
        return std::make_tuple(plan.gap > 0, plan.gap <= 0 ? plan.time : plan.gap, size(play.players[i].place()-flat(ball.at)), play.rank[i]);
    };
    for (int team : sides) {
        const bool receiving = receiver >= 0 && candidates[receiver].team == team;
        if (receiving && plans[receiver].gap <= 0) continue;
        if (path && receiver >= 0 && !receiving) {
            const double deadline = plans[receiver].gap <= 0 ? plans[receiver].time : play.origin+path->end();
            for (int i : order) if (i != receiver && candidates[i].team == team && plans[i].gap <= 0 && plans[i].time <= deadline)
                selected[i] = true;
        } else {
            int best = -1;
            for (int i : order) if (i != receiver && candidates[i].team == team && (best < 0 || priority(i) < priority(best))) best = i;
            if (best >= 0 && !(path && path->ends() && plans[best].gap > 0)) selected[best] = true;
        }
    }

    for (int i = 0; i < play.many(); ++i) if (!selected[i] && given(candidates[i].shape.x))
        target(play.players[i], candidates[i].shape, play.players[i].at.facing, now, 0, true);
    std::sort(order.begin(), order.end(), [&](int a, int b) { return play.rank[a] < play.rank[b]; });
    for (int i : order) if (selected[i]) {
        const Candidate &c = candidates[i];
        Player chosen = plans[i].player;
        if (receiver >= 0 && i != receiver) {
            Player receiving = plans[receiver].player;
            advance(receiving, now, plans[i].time, play.own[receiver]);
            const double clear = .27*receiving.height;
            const Intent &intent = cue(chosen);
            if (size(V2{intent.x, intent.y}-receiving.place()) < clear) {
                const V2 delta = play.players[i].place()-receiving.place();
                const double separation = size(delta);
                if (separation) target(chosen, clamp_target(receiving.place()+(clear/separation)*delta), intent.facing, now, c.delay);
            }
        }
        receive(play, i, chosen, c.delay, c.miss);
        play.players[i] = chosen;
    }
}

extern "C" int physics_earliest_reach(const Ball &ball, const Ball &initial, const Ball &final, const Segment *segments, int count,
                                     bool moving, const Player &player, double delay, double origin, double dt, int most, const Limits &limits,
                                     double jump_speed, bool face_launch, bool prune, bool bounded, bool connected, V2 &score, Player &out)
{
    try {
        Path path;
        if (moving) {
            path.initial = initial; path.final = final; path.tick = dt;
            if (count) path.segments.assign(segments, segments+count);
        }
        const Approach plan = reach(ball, moving ? &path : nullptr, player, delay, origin, dt, most, limits, jump_speed, face_launch, prune, bounded, connected);
        score = {plan.gap, plan.time}; out = plan.player;
    } catch (Trouble trouble) { return trouble; }
    return FINE;
}
