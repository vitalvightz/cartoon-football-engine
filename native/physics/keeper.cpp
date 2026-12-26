#include "physics/plans.hpp"

namespace {

constexpr double HAND_TIME = .30;

double hands_at(Player &proposed, Player &future, V3 point, double at, double speed, double quality, bool diving, bool connected)
{
    const V2 forward = heading(future.at.facing), right = rightwards(forward), delta = flat(point)-future.place();
    const V2 lean = diving ? V2{} : V2{std::clamp(dot(delta, forward), -.65, .65), std::clamp(dot(delta, right), -.65, .65)};
    const double crouch = diving ? 0 : std::clamp(1-point.z, 0., .45);
    Command command = none<Command>();
    command.kind = HAND_SAVE; command.ready_at = at-HAND_TIME/2; command.end_at = command.ready_at+HAND_TIME;
    command.lean = lean; command.crouch = crouch; command.action = SAVES_BY_HAND; command.quality = quality; command.most = speed;
    int count = 0;
    for (int limb : {2, 3}) {
        const V3 destination = point+raised(((limb == 2 ? -1 : 1)*(BALL_RADIUS+.01))*right-.05*forward, 0);
        const V3 away = limb_sweep_towards(future, destination, limb, at, HAND_TIME, speed, lean, crouch, connected);
        if (!given(away.x)) continue;
        command.sweeps[count] = {double(limb), HAND_TIME, 3};
        command.path[3*count] = {}; command.path[3*count+1] = away; command.path[3*count+2] = {};
        ++count;
    }
    if (!count) return FAR;
    future.command = command;
    Body body;
    pose(body, future, at, true, connected);
    double gap = FAR;
    for (int i = 0; i < body.many; ++i) if (zone_in(name_of(i, connected)) == AT_HAND)
        gap = std::min(gap, body.rod[i].room(point)-BALL_RADIUS);
    proposed.command = command;
    return gap;
}

} // namespace

extern "C" int physics_plan_keeper(const Player &player, const Ball &ball, const World &world, const Limits &own, const Limits &shared,
                                   double origin, double delay, double quality, double dive_speed, bool away, int most, bool connected, Player &out)
{
    out = player;
    const double elapsed = ball.elapsed(world.tick), now = origin+elapsed;
    if (player.dive.given() && now < player.dive.ready_at()) return FINE;
    try {
        Path path;
        if (!forecast(path, ball, most, world)) return TOO_MANY;
        double best = FAR;
        const double facing = std::atan2(ball.at.y-player.at.y, ball.at.x-player.at.x);
        for (int tick = 12; tick <= most; tick += 12) {
            const double time = elapsed+tick*world.tick, at = origin+time;
            if (time > path.end()) break;
            if (time-elapsed < delay+HAND_TIME/2) continue;
            const V3 point = path.at(time);
            if ((away ? 105-point.x : point.x) > 16.5 || std::abs(point.y-34) > 20.16) continue;
            Player ground = player;
            target(ground, clamp_target(flat(point)), facing, now, delay);
            Player proposed = ground, future = ground;
            advance(future, now, at, own);
            if (point.z > 1.7 && dive_speed > 0) {
                const Jump jump = takeoff_jump(ground, now, at, point.z-1.7, dive_speed, 0, own, shared.top, true);
                if (jump.given() && jump.launched_at >= now+delay+jump_lead(player, jump.speed) &&
                    (!player.jump.given() || jump.launched_at >= player.jump.ready_at())) {
                    proposed.jump = jump; future = proposed; advance(future, now, at, own);
                }
            }
            double gap = hands_at(proposed, future, point, at, shared.top, quality, false, connected);
            if (gap < best) { best = gap; out = proposed; }
            if (best <= 0) break;

            const double launch = std::max(now+delay+.20, at-.35);
            if (at-launch < .10 || dive_speed <= 0 || (player.jump.given() && launch < player.jump.ready_at())) continue;
            Player takeoff = ground;
            advance(takeoff, now, launch, own);
            const V2 delta = flat(point)-takeoff.place();
            const double distance = size(delta);
            if (!distance) continue;
            const V2 direction = {delta.x/distance, delta.y/distance};
            const double height = share(point.z/takeoff.height), elevation = (27+22*height)*PI/180;
            const double push = push_speed(dive_speed, elevation);
            const double across = push*std::cos(elevation)*push_reach(takeoff.at.facing, direction);
            V2 air = takeoff.velocity()+across*direction;
            double speed = size(air);
            if (speed > shared.top) { air = {air.x*shared.top/speed, air.y*shared.top/speed}; speed = size(air); }
            Dive dive = build_dive(takeoff, launch, push*std::sin(elevation), direction, PI/(.70+.50*height), .45, connected);
            if (!dive.given() || at >= dive.landing_at) continue;
            dive.push = air-takeoff.velocity();
            dive.recovery = std::max(dive.recovery, speed/shared.brake);
            const double flight = dive.landing_at-launch, slide = std::min(dive.recovery, size(takeoff.velocity())/shared.brake);
            const double factor = speed ? flight+slide-.5*shared.brake*square(slide)/speed : flight;
            const V2 rest = takeoff.place()+factor*air;
            if (rest.x < 0 || rest.x > 105 || rest.y < 0 || rest.y > 68) continue;
            proposed = ground; proposed.dive = dive; proposed.jump = none<Jump>();
            future = proposed; advance(future, now, at, own);
            gap = hands_at(proposed, future, point, at, shared.top, quality, true, connected);
            if (gap < best) { best = gap; out = proposed; }
            if (best <= 0) break;
        }
    } catch (Trouble trouble) { return trouble; }
    return FINE;
}
