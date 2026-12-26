#include "physics/plans.hpp"

V3 limb_sweep_towards(const Player &p, V3 point, int limb, double at, double duration, double speed, V2 lean, double crouch, bool connected)
{
    if (!(duration > 0) || !(speed > 0)) return {NONE, 0, 0};
    const Dive &d = p.dive;
    if (d.given() && d.launched_at <= at && at < (d.slides ? d.ready_at() : d.landing_at)) {
        const Person person(p, at, connected);
        const Posed b(person);
        const V3 hip = raised(p.place(), HIP_CENTRE*p.height);
        point = hip+b.rotated(point-hip-V3{0, 0, grounded_shift(b)}, at, true);
    }
    const bool lowered = connected && p.strides() && !d.given() && limb < 2;
    const double z = lowered ? BOOT_SOLE+p.lowered() : p.airborne(at) ? p.jump.height(at) : 0;
    if (lowered) crouch = 0;
    const V2 forward = heading(p.at.facing), right = rightwards(forward);
    const V2 resting = given(p.pose.lean.x) ? p.pose.lean : V2{};
    Standing stance = {raised(p.place(), z), forward, p.height, resting+lean, crouch, NONE, {}};
    const Layout body = layout(stance);
    const int half = 1+13*(limb%2);
    int near = limb < 2 ? half : half+9;
    if (limb < 2 && apart(point, body.at[near+1]) < apart(point, body.at[near])) ++near;
    const V3 delta = point-body.at[near];
    const V3 offset = {dot(flat(delta), forward), dot(flat(delta), right), delta.z};
    const double length = size(offset);
    if (!length) return {NONE, 0, 0};
    double fraction = std::min(1., speed*duration/(2*length));

    Layout reach[3];
    for (int i = 0; i < 3; ++i) {
        stance.lean = resting+(i*.5)*lean; stance.crouch = i*.5*crouch;
        reach[i] = i == 2 ? body : layout(stance);
    }
    const bool fine = lowered || (d.given() && d.slide());
    for (int i = 0; i < (fine ? 64 : 16); ++i) {
        const V3 path[3] = {{}, fraction*offset, {}};
        if (sweep_fits(stance, reach[0], limb, path, 3, duration, 0) &&
            sweep_fits(stance, reach[1], limb, path, 3, duration, 0) &&
            sweep_fits(stance, reach[2], limb, path, 3, duration, 0)) return path[1];
        fraction *= fine ? .95 : .5;
    }
    return {NONE, 0, 0};
}

extern "C" int physics_limb_sweep_towards(const Player &player, const V3 &point, int limb, double at, double duration, double speed,
                                         const V2 &lean, double crouch, bool connected, V3 &out)
{
    try { out = limb_sweep_towards(player, point, limb, at, duration, speed, lean, crouch, connected); }
    catch (Trouble trouble) { return trouble; }
    return FINE;
}

Command foot_out_and_back(const Player &player, int limb, V3 out, V3 home, double ready, double step, double speed, Action action)
{
    Command command = none<Command>();
    if (!(step > 0) || !(speed > 0)) return command;
    const V3 still = {};
    Standing stance = {raised(player.place(), 0), heading(player.at.facing), player.height, {}, 0, NONE, {}};
    Layout bodies[3];
    double rises[3];
    const double times[] = {ready, ready+2.5*step, ready+4*step};
    if (!player.strides()) for (int i = 0; i < 3; ++i) {
        const double at = times[i];
        const bool flies = player.airborne(at);
        stance.origin.z = flies ? player.jump.height(at) : 0;
        rises[i] = flies ? player.jump.speed-GRAVITY*(at-player.jump.launched_at) : 0;
        bodies[i] = layout(stance);
    }
    for (int i = 0; i < 16; ++i) {
        const V3 path[5] = {still, out, out, home, still};
        bool valid = std::max({size(out), size(home), apart(out, home)}) <= speed*step+1e-12;
        if (valid && !player.strides()) for (int j = 0; j < 3; ++j) {
            stance.origin.z = player.airborne(times[j]) ? player.jump.height(times[j]) : 0;
            if (!sweep_fits(stance, bodies[j], limb, path, 5, 4*step, rises[j])) { valid = false; break; }
        }
        if (valid) {
            command.kind = PLAIN; command.ready_at = ready; command.end_at = ready+4*step;
            command.lean = {}; command.crouch = 0; command.sweeps[0] = {double(limb), 4*step, 5};
            command.action = action; command.quality = 1; command.most = speed;
            std::copy_n(path, 5, command.path);
            return command;
        }
        out = .8*out; home = .8*home;
    }
    return command;
}

extern "C" void physics_foot_out_and_back(const Player &player, int limb, const V3 &out, const V3 &home, double ready, double step,
                                          double speed, int action, Command &command)
{
    command = foot_out_and_back(player, limb, out, home, ready, step, speed, Action(action));
}

extern "C" int physics_round_legs(const Player &player, const Player *const *others, int count,
                                  const Command &command, double at, bool connected, Command &out)
{
    out = command;
    if (!count) return FINE;
    try {
        std::vector<Rod> legs;
        Body body;
        for (int i = 0; i < count; ++i) {
            pose(body, *others[i], at, true, connected);
            for (int k = 0; k < body.many; ++k) {
                const Zone zone = zone_in(name_of(k, connected));
                if (zone == AT_FOOT || zone == AT_SHIN || zone == AT_THIGH) legs.push_back(body.rod[k]);
            }
        }
        const int side = 1+int(command.sweeps[0].limb)%2;
        const double duration = command.sweeps[0].lasts;
        Player swinging = player;
        const auto clear = [&](const Command &path) {
            swinging.command = path;
            Meets near[5];
            for (int i = 1; i <= 4; ++i) {
                pose(body, swinging, command.ready_at+i/8.*duration, true, connected);
                for (int k = 0; k < body.many; ++k) {
                    const int name = name_of(k, connected);
                    if (name != named(AT_FOOT, side) && name != named(AT_SHIN, side)) continue;
                    for (const Rod &leg : legs) if (meeting(body.rod[k], leg, 0, near)) return false;
                }
            }
            return true;
        };
        if (legs.empty() || clear(command) || command.sweeps[0].points != 3) return FINE;
        const V3 goal = command.path[1];
        const double flat = size(::flat(goal)), most = command.most*duration/4+1e-12;
        if (!flat) return FINE;
        for (double aside : {.1, .2, .3, .4}) for (double sign : {1., -1.}) {
            const V3 via = {goal.x/2-sign*aside*goal.y/flat, goal.y/2+sign*aside*goal.x/flat, goal.z/2};
            if (size(via) > most || apart(via, goal) > most) continue;
            Command route = command;
            route.sweeps[0].points = 5;
            route.path[1] = via; route.path[2] = goal; route.path[3] = via; route.path[4] = {};
            if (clear(route)) { out = route; return FINE; }
        }
    } catch (Trouble trouble) { return trouble; }
    return FINE;
}

extern "C" int physics_ticks_on(const Player &player, double start, double end, const Limits &limits, Player &out)
{
    out = player;
    try {
        const double span = end-start;
        const double count = std::max(1., std::nearbyint(span/(1/240.)));
        for (double i = 0; i < count; ++i) advance(out, start+span*i/count, start+span*(i+1)/count, limits);
    } catch (Trouble trouble) { return trouble; }
    return FINE;
}
