// Bringing a foot down, and adjusting a step in progress.
#include "body/gait.hpp"
#include "constants.hpp"

// A swinging foot moved by so much, on its way from there to where it was going to land.
void move_foot(Gait &gait, Side side, V2 by) { Foot &foot = gait.feet[side]; foot.anchor = foot.anchor+by; foot.astray = foot.astray+by; }

// Each swinging foot still on its way to where it was going to land, as a knock changes the body's velocity.
void knock(Gait &gait, V2 at, V2 before, V2 after, double facing, double height)
{
    Gait was = gait, goes = gait;
    was.style = heading_style(gait.style, before, facing); goes.style = heading_style(gait.style, after, facing);
    const Moment m(was, at, before, facing, height), n(goes, at, after, facing, height);
    for (Side side : {LEFT, RIGHT}) if (Foot &foot = gait.feet[side]; !foot.planted()) {
        auto aim = [&](const Moment &now) { const double rate = now.rate(side); return now.landing(side, rate ? (foot.land-gait.phase)/rate : 0.); };
        foot.astray = foot.astray+aim(m)-aim(n);
    }
}

// How far a foot that has just landed is from where the body's velocity needs it, over what it was already ``astray`` by. To
// be caught, a body needs its foot 1/``rate`` s of a knock's velocity further on (XcoM, Hof 2005); its stride would take it
// further still at walking pace, so a foot astray misses by that much less there.
V2 landed_short(const Moment &m, Side side, double when, double rate, V2 astray)
{
    const Foot &foot = m.gait->feet[side]; V2 aim, after;
    const double since = given(foot.landed) ? when-foot.landed : 0., stride = m.speed ? m.time.duty*m.time.period*m.share : FAR;
    m.to(m.at-since*m.velocity).landing_aim(side, 0, aim, after);
    return aim-foot.anchor+(stride ? std::max(0., 1-1/(rate*stride)) : 0.)*astray;
}

// Where a foot in the air ``high`` over a turf point comes along with a leg that is too short for it, straight towards the hip,
// or a hip that extends no further.
V2 hung(const Moment &m, Side side, V2 at, double high, double when, double drop)
{
    const double leg = meeting_leg(m); const V3 hip = m.hip(side, drop); const V2 under = flat(hip);
    const double lacks = std::max(0., hip.z-Reach(Boot(at, m.facing, m.height), under, leg, high).top());
    const double out = std::min(leg, size(at-under)), deep = std::sqrt(leg*leg-out*out)+lacks;
    const V2 point = under+std::min(1., leg/std::sqrt(out*out+deep*deep))*(at-under);
    Gait gait = *m.gait; Moment then = m;
    move_foot(gait, side, point-at); then.gait = &gait;
    const V3 ankle = gait_foot(then, side, when, drop).at;
    return point+std::max(0., dot(under-flat(ankle), m.forward)-reach_behind(hip.z-ankle.z, THIGH*m.height, SHIN*m.height))*m.forward;
}

// Whether a leg reaches the turf at all from the hip's height now; always, with the other foot down.
bool meets_turf(const Moment &m, Side side) { return !m.gait->airborne() || m.gait->rise.z <= meeting_rise(m, side); }

// Strides a second for a body in the air: gravity decides when it comes down to the height it lands at, and the next foot is
// timed to be there. (Hopping, the leading foot waits for the turf and the other swings on.)
double landing_rate(const Moment &m, double rate, double dt)
{
    const Gait &gait = *m.gait;
    if (!gait.rises() || !gait.airborne() || !rate || gait.hops()) return rate;
    const double z = gait.rise.z, v = gait.rise.v, fall = (v+std::sqrt(std::max(0., v*v+2*GRAVITY*(z+m.running_level()))))/GRAVITY;
    const double swing = std::min(gait.feet[LEFT].land, gait.feet[RIGHT].land)-gait.phase;
    // Hurried, it lands this tick at the soonest and does not overshoot.
    return std::min({SWING_HURRY*rate, std::max(rate, swing/dt), std::max(rate/SWING_HURRY, fall > 0 ? swing/fall : FAR)});
}

// The gait of a body that has moved at this velocity for a while.
Gait steady_gait(V2 at, V2 velocity, double facing, double height, double phase, double when, const Style &was, bool seed)
{
    Gait gait{};
    gait.phase = phase; gait.velocity = velocity; gait.style = heading_style(was, velocity, facing); gait.swing = MAX_SWING;
    gait.lean = trunk_lean(velocity, {0, 0}, facing, height, gait.style);
    gait.pelvis = gait.pelvis_rate = gait.means = {NONE, NONE};
    gait.arm_rate = {{NONE, NONE, NONE, NONE}}; gait.rise = {NONE, NONE, NONE, NONE}; gait.hop = {NONE, NONE, NONE};
    for (double &v : gait.air) v = NONE;
    gait.aim = gait.shifts = NONE;
    Moment m(gait, at, velocity, facing, height);
    gait.pelvis = {m.turn.at(phase), m.tilt.at(phase)};
    const double contact = m.speed ? m.time.duty*m.time.period : 0.;
    for (Side side : {LEFT, RIGHT}) {
        Foot &foot = gait.feet[side];
        foot = {{}, NONE, NONE, facing, NONE, NONE, NONE, NONE, NONE, {}, {}, {}, NONE, {NONE, NONE}, NONE, 0};
        const double local = part(phase-BEATS[side]), since = m.speed ? local*m.time.period : 0.;
        foot.anchor = m.own_side(at+(contact*m.share-since)*velocity+m.offset(side), side, 0);
        if (!m.speed || local < m.time.duty) { if (m.speed) foot.landed = when-since; continue; }
        // (It left the turf where its contact ended.)
        foot.anchor = m.own_side(at-((local-m.time.duty)*m.time.period+contact*m.share)*velocity+m.offset(side), side, 0);
        foot.lift = phase-(local-m.time.duty); foot.land = phase-local+1;
    }
    Wave arms[4];
    arm_waves(gait, height, arms);
    for (int i = 0; i < 4; i++) gait.arms.at[i] = arms[i].at(phase);
    if (!seed) return gait;
    // The vertical state this steady gait would have: its height and speed.
    const double now = -Moment(gait, at, velocity, facing, height).stance_drop(when);
    if (!m.speed) { gait.rise = {now, 0, 1, now}; return gait; }
    const double dt = 1/960.; const V2 later = at+dt*velocity;
    const Gait after = steady_gait(later, velocity, facing, height, phase+dt/m.time.period, when+dt, was, false);
    const double then = -Moment(after, later, velocity, facing, height).stance_drop(when+dt);
    gait.rise = {now, (then-now)/dt, gait.airborne() ? 0. : 1., now};
    return gait;
}

// The heading a body turning to ``wanted`` this tick gets to over its boots. The hips turn no further than their range over a
// boot on the turf, and turn evenly, to run out of it as the next foot takes over.
double turned_over(const Moment &m, double wanted, double dt)
{
    const double turn = wrapped(wanted-m.facing), way = std::copysign(1., turn);
    double room = FAR;
    for (const Foot &foot : m.gait->feet) if (foot.planted() && given(foot.yaw)) room = std::min(room, HIP_ROTATION-way*wrapped(m.facing-foot.yaw));
    if (!turn || room == FAR) return wanted;
    double left = stance_left(m);
    if (!given(left)) {
        left = 0;
        for (const Foot &foot : m.gait->feet) if (!foot.planted()) left = std::max(left, (foot.land-m.gait->phase)/m.rate());
    }
    return wrapped(m.facing+way*std::min(std::abs(turn), std::max(0., room)*dt/std::max(dt, left)));
}

// How far a walker's trailing foot has rolled up onto its toes, once the other foot bears weight.
double pre_swing(const Moment &m, Side side, double when)
{
    const Foot &foot = m.gait->feet[side], &next = m.gait->feet[other(side)];
    if (!m.speed || !given(when) || !next.planted() || !given(next.landed) || (given(foot.landed) && foot.landed >= next.landed) || m.time.duty <= .5) return 0;
    // It comes in as walking does: both feet share a tenth of the stride.
    return std::min(1., m.speed)*smooth(10*(m.time.duty-.5))*smooth((when-next.landed)/((m.time.duty-.5)*m.time.period));
}

// Ankle, boot pitch and ankle bend of a foot the gait moves, with the pelvis ``drop`` below standing: planted, it rolls on its
// heel or ball as far as the leg needs; swinging, it hangs from the shin between the pitch it left the turf with and the one it
// meets it with.
Ankle gait_foot(const Moment &m, Side side, double when, double drop)
{
    const Gait &gait = *m.gait; const Foot &foot = gait.feet[side]; const Step step = foot_path(m, side, when, true);
    const V3 hip = m.hip(side, drop); const V2 under = flat(hip); const Boot boot(step.at, step.yaw, m.height);
    Reach reach(boot, under, meeting_leg(m), step.high);
    if (foot.planted()) {
        double pitch = heel_up(reach.pitch(hip.z), hip, boot);
        if (foot.heel) pitch = std::min(pitch, foot.heel);
        const double since = given(foot.eased) ? foot.eased : foot.landed;
        // Landing on its heel or toes, it rolls flat, not at once.
        if (given(foot.pitch) && foot.pitch && given(since) && given(when)) pitch += (1-smooth((when-since)/FOOT_FLAT))*(foot.pitch-pitch);
        pitch += pre_swing(m, side, when)*(std::min(pitch, reach.limit())-pitch);
        const V3 ankle = boot.ankle(pitch);
        return {ankle, pitch, pitch+shin_lean(hip, ankle, boot.toe, m.height)};
    }
    // A swinging foot hangs from its leg: no lower than the leg reaches.
    reach.lift += std::max(0., hip.z-reach.top());
    double pitch = reach.pitch(hip.z), away = 0;
    const double s = (gait.phase-foot.lift)/(foot.land-foot.lift);
    double left = 1-smooth(2*s), lands = smooth((s-.6)/.4);
    if (gait.jumping()) {
        // In a jump the turf, not the stride, says when.
        away = smooth((when-gait.hop.since)/HOP_FOLDS);
        const double one = gait.feet[LEFT].land, two = gait.feet[RIGHT].land, first = m.speed > WALKS_IN ? std::min(one, two) : std::max(one, two);
        const double rate = m.rate(side), due = (std::max(first, foot.land)-gait.phase)/(rate ? rate : 1.);
        left = std::min(left, 1-away); lands = std::max((1-away)*lands, 1-smooth(due/HOP_FOLDS));
    }
    if (lands) pitch += lands*(heel_up(pitch, hip, boot)-pitch);
    const double meets = pitch;
    if (given(foot.pitch)) {
        // Its heel stays up at least as far as the leg needs to reach it.
        const double held = pitch+left*(foot.pitch-pitch);
        pitch = pitch >= 0 ? held : std::min(pitch, held);
    }
    V3 ankle = boot.ankle(pitch); ankle.z += reach.lift;
    const double lean = shin_lean(hip, ankle, boot.toe, m.height);
    // Stepping on the spot, it holds the boot as level as the ankle can; in a jump the toes come to hang.
    double held = SWING_ANKLE+on_the_spot(m.speed)*std::max(0., std::min(ANKLE_DORSIFLEXION, lean)-SWING_ANKLE);
    held += away*(JUMP_ANKLE-held);
    const double bend = held+left*((given(foot.bend) ? foot.bend : 0.)-held);
    pitch = (1-lands)*(bend-lean)+lands*meets;
    // The leg lifts it clear of the turf rather than the turf bending it up.
    ankle.z = std::max(ankle.z, boot.ankle(pitch).z);
    return {ankle, pitch, pitch+lean};
}

// Each planted heel as far up as it has come this tick.
void hold_heels(Gait &gait, const Moment &m, double when, double dt)
{
    const double drop = m.drop(when), leg = meeting_leg(m);
    double up[2] = {0, 0};
    for (Side side : {LEFT, RIGHT}) if (const Foot &foot = gait.feet[side]; foot.planted()) {
        const V3 hip = m.hip(side, drop); const Boot boot(foot.anchor, foot_yaw(gait, side, m.facing), m.height);
        up[side] = std::min({0., foot.heel+HEEL_LOWERS*dt, heel_up(Reach(boot, flat(hip), leg).pitch(hip.z), hip, boot)});
    }
    for (Side side : {LEFT, RIGHT}) gait.feet[side].heel = up[side];
}

// Shoulders and elbows of a gait's speed and push, swinging with its phase (body/arms.py).
void arm_waves(const Gait &gait, double height, Wave waves[4])
{
    const Style &style = gait.style; const double speed = size(gait.velocity);
    double running = timing(speed, height, style).running;
    // The arms answer the turn the legs' push gives the body, so a hard push ahead takes a runner's arms however slow it still is.
    // (Braced against another body, or going sideways, it has them for that.)
    if (given(gait.means.x) && given(gait.aim) && !any(gait.brace)) running = std::max(running, std::min(1., dot(gait.means, heading(gait.aim))/RUN_PUSH));
    const double walk = WALK_SWING*std::min(1.5, speed/1.4), run = RUN_SWING+(SPRINT_SWING-RUN_SWING)*share((speed-3)/6);
    const double elbow = style.walk_elbow+running*(style.run_elbow-style.walk_elbow);
    // One arm swings less than the other by the asymmetry index; together they keep the style's mean swing.
    const double lean = style.arm_asymmetry, mean = 1-std::abs(lean)/2, left = (lean >= 0 ? 1 : 1+lean)/mean, right = (lean <= 0 ? 1 : 1-lean)/mean;
    // Neither arm swings back past the shoulder's extension; a wide swing is held there with its left-right balance kept.
    double swing = (walk+running*(run-walk))*style.arm_swing;
    if (const double widest = swing*std::max(left, right)) swing *= std::min(1., -SHOULDER_FLEXION[0]/widest);
    waves[0] = {0, -swing*left, 0};
    waves[1] = {0, swing*right, -style.arm_phase};
    waves[2] = {std::clamp(elbow+style.elbow_difference/2, 0., ELBOW_FLEXION), 0, 0};
    waves[3] = {std::clamp(elbow-style.elbow_difference/2, 0., ELBOW_FLEXION), 0, 0};
}

Steered steer(Gait &gait, const Moment &m, Side side, V2 aside)
{
    const double rate = m.rate(side), left = rate ? std::max(0., m.gait->feet[side].land-m.gait->phase)/rate : 0., settles = SWING_CORRECTION*left;
    const V2 was = m.landing(side, left);
    gait = *m.gait; Foot &foot = gait.feet[side]; foot.aside = aside;
    Moment n = m; n.gait = &gait;
    const V2 to = n.landing(side, left)-foot.astray;
    foot.astray = was-to;
    return {to, 1-(1+settles)*std::exp(-settles)};
}
