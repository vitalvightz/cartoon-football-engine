#include "physics/plans.hpp"

Jump takeoff_jump(const Player &ground, double now, double at, double rise, double capacity, int foot, const Limits &limits, double top, bool runup)
{
    if (rise <= 0) return none<Jump>();
    const double *style = TAKEOFF+3*foot;
    double vertical = std::min(capacity*(style[0]+(runup ? style[1] : 0)), std::sqrt(2*GRAVITY*rise));
    Player end = ground;
    if (ground.strides()) {
        advance(end, now, at, limits);
        const V2 v = end.velocity();
        vertical = std::min(vertical, running_spring(timing(std::hypot(v.x, v.y), ground.height, ground.gait.style)));
    }
    const double start = at-vertical/GRAVITY;
    if (start <= now) return none<Jump>();
    Player launch = ground;
    advance(launch, now, start, limits);
    if (!ground.strides()) advance(end, now, at, limits);
    const double rises = at-start;
    V2 wanted = { (end.at.x-launch.at.x)/rises, (end.at.y-launch.at.y)/rises };
    if (ground.strides()) {
        const V2 v = launch.velocity();
        const double carry = spring_carry(vertical, ground.height, std::hypot(v.x, v.y), ground.gait.style);
        wanted = {v.x+(wanted.x-v.x)*rises/(rises+carry), v.y+(wanted.y-v.y)*rises/(rises+carry)};
    }
    const V3 plan = plan_takeoff(capacity, launch.velocity(), launch.at.facing, vertical, wanted, top, foot, runup);
    return given(plan.z) ? Jump{start, plan.z, .25, flat(plan), {}, {}, {}} : none<Jump>();
}

Dive build_dive(const Player &player, double launch, double speed, V2 direction, double rotation_rate, double recovery, bool connected)
{
    const double until = launch+2*speed/GRAVITY+1;
    Dive dive = {};
    dive.launched_at = launch; dive.speed = speed; dive.direction = direction; dive.rotation_rate = rotation_rate;
    dive.landing_at = until; dive.recovery = recovery; dive.lead = NONE; dive.recline = dive.slow = dive.bent = dive.front = 1;
    dive.get_up = GET_UP;
    for (V3 &foot : dive.feet) foot = {NONE, NONE, NONE};
    for (V3 &hand : dive.hands) hand = {NONE, NONE, NONE};

    const V3 hip = raised(player.place(), HIP_CENTRE*player.height);
    struct Point { double along, high, radius; };
    Point points[2*BONES];
    int count = 0;
    const auto add = [&](V3 at, double radius) {
        points[count++] = {dot(flat(at-hip), direction), at.z-hip.z, radius};
    };
    if (connected) {
        Player upright = player;
        upright.dive = none<Dive>();
        Body body;
        pose(body, upright, launch, true, true, false);
        for (int i = 0; i < body.many; ++i) {
            const Rod &bone = body.rod[i];
            if (bone.radius == STUD_TIP) continue;
            if (bone.square) {
                add(bone.at(-1), bone.thick(-1));
                add(bone.at(1), bone.thick(1));
            } else add(bone.centre, bone.radius);
        }
    } else {
        const Layout body = layout({raised(player.place(), 0), heading(player.at.facing), player.height,
                                    given(player.pose.lean.x) ? player.pose.lean : V2{}, 0, NONE, {}});
        for (int i = 0; i < LAYOUT; ++i) add(body.at[i], body.radius[i]);
    }

    const auto clears = [&](double elapsed) {
        const double t = (launch+elapsed)-launch, angle = std::min(PI/2, t*rotation_rate);
        const double c = std::cos(angle), s = std::sin(angle);
        const double lifted = speed*t-.5*GRAVITY*t*t;
        for (int i = 0; i < count; ++i) {
            const Point &p = points[i];
            if (hip.z+(p.high*c-p.along*s)+lifted-p.radius <= 0) return false;
        }
        return true;
    };
    const int ticks = int(std::ceil((until-launch)/(1/240.)));
    for (int tick = 1; tick < ticks; ++tick) {
        const double at = tick*(1/240.);
        if (clears(at)) continue;
        double low = (tick-1)*(1/240.), high = at;
        for (int i = 0; i < 24; ++i) {
            const double mid = (low+high)/2;
            if (clears(mid)) low = mid;
            else high = mid;
        }
        if (high <= 1e-7) break;
        dive.landing_at = launch+high;
        return dive;
    }
    return none<Dive>();
}

extern "C" int physics_takeoff_jump(const Player &ground, double now, double at, double rise, double capacity, int foot,
                                    const Limits &limits, double top, bool runup, Jump &out)
{
    try {
        out = takeoff_jump(ground, now, at, rise, capacity, foot, limits, top, runup);
    } catch (Trouble trouble) { return trouble; }
    return FINE;
}

extern "C" int physics_build_dive(const Player &player, double launch, double speed, const V2 &direction, double rotation_rate,
                                 double recovery, bool connected, Dive &out)
{
    try { out = build_dive(player, launch, speed, direction, rotation_rate, recovery, connected); }
    catch (Trouble trouble) { return trouble; }
    return FINE;
}
