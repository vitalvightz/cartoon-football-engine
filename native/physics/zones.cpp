// A player's collision parts at a moment.
#include "constants.hpp"
#include "physics/press.hpp"
#include <cstring>

namespace {

struct Row { double ahead, aside, up, radius; };        // of stature, from between the soles
constexpr Row HEAD_AT = {0, 0, .94, .06}, FOOT_AT[2] = {{-.02, .095, .04, .04}, {.05, .095, .04, .04}}, SHIN_AT[2] = {{0, .095, .13, .048}, {0, .095, .24, .048}},
    THIGH_AT[2] = {{0, .095, .34, .065}, {0, .095, .45, .065}}, ARM_AT[3] = {{0, .135, .77, .045}, {0, .16, .66, .04}, {0, .16, .59, .037}}, HAND_AT = {0, .16, .51, .04},
    TORSO_AT[2] = {{0, .045, .55, .085}, {0, .045, .65, .085}}, CHEST_AT = {0, .045, .76, .09};

// Placing those rows, leant and crouched.
struct Laying {
    const Standing &s; V2 left, way = {1, 0}, leg_way = {1, 0}; double c = 1, sn = 0, leg_c = 1, leg_s = 0;
    Laying(const Standing &s) : s(s), left(leftwards(s.forward))
    {
        if (const double angle = size(s.lean)) { way = {s.lean.x/angle, -s.lean.y/angle}; c = std::cos(angle); sn = std::sin(angle); }
        if (!given(s.leg)) return;
        if (const double angle = size(s.leg_lean)) { leg_way = {s.leg_lean.x/angle, -s.leg_lean.y/angle}; leg_c = std::cos(angle); leg_s = std::sin(angle); }
    }
    V3 at(double ahead, double aside, double up) const
    {
        if (s.crouch) up -= share((up-.04)/.51)*s.crouch/s.height;
        return s.origin+s.height*raised(ahead*s.forward+aside*left, up);
    }
    V3 upper(const Row &r, double side) const
    {
        const double u = r.ahead, v = side*r.aside, along = u*way.x+v*way.y, more = along*(c-1)+(r.up-.55)*sn;
        return at(u+way.x*more, v+way.y*more, .55+(r.up-.55)*c-along*sn);
    }
    V3 lower(const Row &r, Side side, bool foot = false) const
    {
        double u = r.ahead, v = sign(side)*r.aside, w = r.up;
        if (given(s.leg) && s.leg == side) {
            const double along = u*leg_way.x+(v-sign(side)*.095)*leg_way.y, more = along*(leg_c-1)+(w-.55)*leg_s;
            u += leg_way.x*more; v += leg_way.y*more; w = .55+(w-.55)*leg_c-along*leg_s;
            if (foot) w = std::max(r.radius, w);
        }
        V3 p = at(u, v, w);
        // A body lowered below standing bends its knees: the feet stay on the turf.
        if (foot) p.z = std::max(s.height*r.radius, p.z);
        return p;
    }
};

}

Upper upper_layout(const Standing &s)
{
    const Laying lay(s); Upper u;
    u.head = lay.upper(HEAD_AT, 0);
    for (Side side : {LEFT, RIGHT}) {
        for (int i : {0, 1}) u.torso[side][i] = lay.upper(TORSO_AT[i], sign(side));
        for (int i : {0, 1, 2}) u.arm[side][i] = lay.upper(ARM_AT[i], sign(side));
        u.chest[side] = lay.upper(CHEST_AT, sign(side)); u.hand[side] = lay.upper(HAND_AT, sign(side));
    }
    return u;
}

void foot_layout(const Standing &s, Side side, V3 out[2]) { const Laying lay(s); for (int i : {0, 1}) out[i] = lay.lower(FOOT_AT[i], side, true); }

Layout layout(const Standing &s)
{
    const Laying lay(s); const Upper u = upper_layout(s); Layout out; int n = 0;
    auto add = [&](V3 at, const Row &r) { out.at[n] = at; out.radius[n++] = s.height*r.radius; };
    add(u.head, HEAD_AT);
    for (Side side : {LEFT, RIGHT}) {
        for (const Row &r : FOOT_AT) add(lay.lower(r, side, true), r);
        for (const Row &r : SHIN_AT) add(lay.lower(r, side), r);
        for (const Row &r : THIGH_AT) add(lay.lower(r, side), r);
        for (int i : {0, 1, 2}) add(u.arm[side][i], ARM_AT[i]);
        add(u.hand[side], HAND_AT);
        for (int i : {0, 1}) add(u.torso[side][i], TORSO_AT[i]);
        add(u.chest[side], CHEST_AT);
    }
    return out;
}

// What it does with its limbs at a moment of its action.
static Acts acts(const Player &p, double time)
{
    const Command &c = p.command; Acts out;
    if (c.kind == LEAN) {
        const V2 lean = (1-std::abs(2*share((time-c.ready_at)/(c.end_at-c.ready_at))-1))*c.lean;
        if (given(c.thigh)) { out.leg = c.thigh; out.leg_lean = lean; } else out.lean = lean;
        return out;
    }
    if (c.kind != PLAIN) {
        const double amount = 1-std::abs(2*(time-c.ready_at)/c.sweeps[0].lasts-1);
        out.lean = amount*c.lean;
        // A connected body crouches with its legs instead (Gait's posture).
        if (!p.strides() || c.kind == HAND_SAVE) out.crouch = amount*c.crouch;
    }
    const V2 forward = heading(p.at.facing); const V3 *path = c.path;
    for (const Sweep &sweep : c.sweeps) if (given(sweep.limb)) {
        const double part = sweep.lasts/(sweep.points-1), elapsed = std::clamp(time-c.ready_at, 0., sweep.lasts); const int limb = int(sweep.limb), i = std::min(int(sweep.points)-2, int(elapsed/part));
        const V3 swing = (1/part)*(path[i+1]-path[i]), at = path[i]+(elapsed-i*part)*swing;      // ahead, right, up
        out.limbs[limb] = {at.x, -at.y, at.z}; out.swings[limb] = raised(swing.x*forward+swing.y*rightwards(forward), swing.z);
        if (limb < 2) out.away[limb] = std::min({1., (time-c.ready_at)/part, (c.end_at-time)/part});
        path += int(sweep.points);
    }
    return out;
}

Person::Person(const Player &q, double when, bool full, bool acting)
    : gait(q.gait), at(q.place()), velocity(q.velocity()), facing(q.at.facing), height(q.height), mass(q.mass), time(when), connected(full),
      lean(given(q.pose.lean.x) ? q.pose.lean : V2{0, 0}), jump(q.jump), dive(q.dive), bent(q.bent), squared(q.squared), spin(q.spin), hurt(q.clutches() ? q.hurt : Hurt{NONE, NONE, NONE, NONE}),
      gaze(given(q.gaze.heading) ? Gaze{std::clamp(wrapped(q.gaze.heading-facing), -NECK_EASY-SPINE_TWIST, NECK_EASY+SPINE_TWIST), q.gaze.down} : Gaze{0, 0})
{
    if (acting && q.command.at(time)) acts = ::acts(q, time);
    std::copy_n(q.aside, 4, aside);
    for (Side side : {LEFT, RIGHT}) { arms[side] = q.hands[side].arm; wrists[side] = q.wrists[side].wrist; }
    ducks = q.dive.given() && given(q.swung.x);
}

Posed::Posed(const Person &person)
    : p(person), m(p.gait, p.at, p.dive.given() ? p.gait.velocity : p.velocity, p.facing, p.height), forward(heading(p.facing)), right(-1*leftwards(forward)),
      laid(p.dive.given() ? p.dive.laid_out(p.time) : 0), up(0), rises(0)
{
    if (!p.strides()) m.pelvis = {0, 0};
    // A jump holds the body only while it is in the air; a gait carries that itself.
    const double t = p.time-p.jump.launched_at;
    if (!(p.connected && p.strides()) && given(p.jump.speed) && t >= 0 && t < 2*p.jump.speed/GRAVITY) { up = p.jump.height(p.time); rises = p.jump.speed-GRAVITY*t; }
    if (!p.connected) return;
    // Boots lift the standing body by their sole; the gait lowers it. (Easing out: a leg all but straight swings its foot
    // centimetres for millimetres of hip.)
    up += BOOT_SOLE;
    if (!p.strides()) return;
    up -= square(1-laid)*m.drop(p.time);
    if (p.gait.flies()) rises = p.gait.rise.v;
}

namespace {

Standing standing(const Posed &b, bool acting)
{
    const Person &p = b.p; V2 lean = {0, 0};
    if (p.connected && p.strides()) {
        // The trunk leans with the gait's push, and the posture held by choice.
        const Gait &g = p.gait;
        lean = {g.lean.x+g.posture.lean.x, g.lean.y+g.posture.lean.y+g.chest.chest-g.chest.hips};
    } else lean = p.lean;
    if (p.connected) lean = bounded_lean(lean);
    Standing s = {raised(p.at, b.up), b.forward, p.height, lean, 0, NONE, {0, 0}};
    if (acting) {
        if (any(p.acts.lean)) { s.lean = lean+p.acts.lean; if (p.connected) s.lean = bounded_lean(s.lean); }
        s.crouch = p.acts.crouch; s.leg = p.acts.leg; s.leg_lean = p.acts.leg_lean;
    }
    return s;
}

// The trunk and arms of a body as it stands and leans, bent between its joints if it strides.
Upper upright(const Posed &b, const Standing &s)
{
    const Person &p = b.p; Upper u = upper_layout(s); V3 hands[2] = {u.hand[0], u.hand[1]};
    if (p.connected && p.strides() && !given(s.leg)) {
        // Laid out, it is as straight as it fell.
        const double stride = 1-b.laid, look = p.gaze.heading;
        bend_spine(u, p.height, b.forward, stride*b.m.pelvis, stride*(1-p.squared)*shoulders_turn(p.gait, p.height, look), stride*std::max(0., p.gait.posture.lean.x),
                   {p.facing+stride*look, p.ducks ? p.gaze.down : stride*p.gaze.down}, stride);
    }
    for (Side side : {LEFT, RIGHT}) if (given(p.acts.limbs[2+side].x)) u.hand[side] = hands[side]+b.own(p.acts.limbs[2+side]);
    return u;
}

struct FootWay { double yaw = NONE, pitch = NONE, share = 0; bool on_shin = false; V3 lies = {}; double turf = 0, sole = 0; };       // lies: where a fallen leg's ankle comes to lie, or a slider's is set down to get up; turf: how far it is, its sole so

// Where each ankle is to be, and how its boot turns (NaN: as the ankle does). An action's foot goes from its stride to its
// first point and comes back there from its last.
void place_feet(const Posed &b, const Standing &s, double shift, V3 ankles[2], FootWay ways[2])
{
    const Person &p = b.p; const Dive &d = p.dive; const double h = p.height, time = p.time, laid = b.laid; const bool falling = d.given() && d.falls;
    const bool sliding = d.given() && d.slide();
    Standing still = s; still.leg = NONE;
    const double drop = square(1-laid)*b.m.drop(time), loose = falling ? d.loose(time) : 0;
    for (Side side : {LEFT, RIGHT}) {
        const bool acts = given(p.acts.limbs[side].x), free = !acts && !(given(s.leg) && s.leg == side); V3 spheres[2];
        foot_layout(free ? s : still, side, spheres);
        const V3 middle = ::middle(spheres[0], spheres[1]); V3 &at = ankles[side]; FootWay &way = ways[side];
        const double away = acts ? p.acts.away[side] : free ? 0 : 1;
        at = middle;
        if (acts) at = at+b.own(p.acts.limbs[side]);
        if (!free && away == 1 && given(s.leg)) { foot_layout(s, side, spheres); at = ::middle(spheres[0], spheres[1]); }
        if (!p.strides()) continue;
        if (free) {
            way.yaw = foot_yaw(p.gait, side, p.facing);
            if (falling) {
                // It keeps its heading until the body has swung a quarter turn from it, then less and less.
                const double turn = wrapped(way.yaw-p.facing);
                way.yaw = p.facing+(1-loose)*turn*std::min(1., 1+std::cos(turn));
            }
        }
        if (d.given() && d.turn && sliding && side == d.leading()) way.yaw = p.facing+laid*d.turn;
        if (away == 1) continue;
        const Ankle foot = gait_foot(b.m, side, time, drop); V3 target = foot.at;
        const V3 gone = b.own(p.aside[2+side]);       // on its way back after getting up
        if (falling) {
            // Its feet stay on the turf as its hips go down, so its knees bend, until the legs come to lie as the body does.
            // Getting up it sets them a little ahead, under its bent body.
            const bool rising = time > d.rising_at(); const double stands = ANKLE*h+BOOT_SOLE, under = rising ? .1*h*d.hips(time) : 0;
            // Going down, they are where they were when the legs went.
            if (time < d.rising_at()) target = d.foot(side, p.at, time);
            // As it stands again its heels are up as far as its stance has them.
            double high = time < d.rising_at() ? std::max(stands, target.z) : stands;
            high += d.up(time, .5, 1)*(target.z-high);
            // One the body has left out of its leg's reach comes along, as the stride lets go of the leg.
            const V2 root = p.at-(sign(side)*HIP_JOINT*h)*b.right, off = flat(target)-root;
            const double reach = std::sqrt(std::max(0., square((THIGH+SHIN)*h)-square(HIP*h+shift-high)));
            const V3 planted = b.stood(raised(root+(1-std::min(1., 5*std::abs(laid))*std::max(0., 1-reach/std::max(1e-9, size(off))))*off+under*b.forward, high), shift);
            const V2 leg = lying_leg(b, side).ankle;
            const V3 lies = raised(p.at+leg.x*b.forward-(sign(side)*HIP_JOINT*h)*b.right, HIP*h+leg.y);
            way.lies = at+(1-away)*(lies+gone-middle); at = at+(1-away)*(planted+gone-middle);
            // Off the turf its boot hangs from the shin it falls with.
            const bool turf = p.gait.feet[side].planted();
            way.pitch = turf ? foot.pitch : foot.bend; way.share = 1; way.on_shin = !turf;
            continue;
        }
        // A slide's legs lie out straight, toes pointed; it leads with its ankle locked.
        way.pitch = foot.pitch-laid*(foot.pitch+ANKLE_PLANTARFLEXION); way.share = 1-away;
        V3 by = ((1-laid)*(1-away))*(target-middle);
        if (sliding) {
            if (side == d.leading() || d.trail != 0) {
                // The ankle is its own, wherever the leg swings.
                way.pitch = (1-laid)*foot.pitch-laid*ANKLE_PLANTARFLEXION*(1-d.toes); way.share = std::max(laid, way.share); way.on_shin = true;
            }
            if (side != d.leading() && d.trail == 2) {
                const double open = LEGS_APART*(1-share((time-d.landing_at)/LEGS_CLOSE)), leg = HIP*h;
                by = by+laid*raised((-sign(side)*std::sin(open)*leg)*b.right, (1-std::cos(open))*leg);
            }
            if (side != d.leading() && d.trail == 0) {
                auto tuck = [&](int i) { return (SLIDE_TUCK[i]+d.tuck*(SLIDE_HURDLE[i]-SLIDE_TUCK[i]))*h; };
                const V3 tucked = raised(p.at-tuck(2)*b.forward+(sign(side)*(tuck(1)-HIP_JOINT*h))*b.right, HIP*h-tuck(0));
                by = by+laid*(tucked-middle);
            }
        }
        at = at+by+(1-away)*gone;
        if (sliding && time > d.rising_at()) {
            // It gets up over the foot it led with, the other shin still on the turf, and then steps that foot under as well. Each is set
            // down ahead of its seat, which comes on over them.
            way.turf = (1-away)*(side == d.leading() ? d.up(time, 0, .4) : d.up(time, .3, .7));
            const double stands = ANKLE*h+BOOT_SOLE, on = d.up(time, .5, 1), ahead = d.hips(time)*std::max(0., SLIDE_SIT*h-dot(flat(target)-p.at, b.forward));
            way.sole = on*foot.pitch-d.angle(time);
            way.lies = b.stood(raised(flat(target)+ahead*b.forward, stands+on*(target.z-stands)), shift)+gone;
        }
    }
}

struct Fallen { double level, held, loose; };

Leg place_leg(const Posed &b, Side side, V3 target, const FootWay &way, const Fallen *fallen, double ground, double tilt)
{
    const Person &p = b.p; const double h = p.height, upper = THIGH*h, lower = SHIN*h, floor = ground+ANKLE*h+BOOT_SOLE;
    const V3 hip = raised(p.at+(sign(side)*HIP_JOINT*h)*(std::cos(b.m.pelvis.x)*leftwards(b.forward)+std::sin(b.m.pelvis.x)*b.forward),
                          b.up+HIP*h+sign(side)*HIP_JOINT*h*std::sin(b.m.pelvis.y));
    const V2 toes = given(way.yaw) ? heading(way.yaw) : b.forward;
    V2 knees = b.forward;
    // Down on the turf no planted boot turns a slider's knees; its folded leg lies on its outside, knee out.
    if (!(p.dive.given() && p.dive.slide())) { if (given(way.yaw)) knees = knee_way(b.forward, toes); }
    else if (p.dive.folds() && side != p.dive.leading()) knees = (1-b.laid)*b.forward-(b.laid*sign(side))*b.right;
    const BootShape shape(h, side); Leg leg; leg.hip = hip; Limb at; double pitch, roll;
    auto stand = [&](V3 to) { return solve_leg(hip, to, floor, upper, lower, b.forward, side, knees, tilt); };
    auto shin_pitch = [&](V2 along) { const V3 shin = at.joint-at.end; return -std::atan2(dot(flat(shin), along), shin.z); };
    if (fallen) {
        const double held = fallen->held;
        // It comes to lie from where the leg can be: the foot's place on the turf may be out of its reach, past the hip.
        if (fallen->loose) target = between(folded_leg(hip, target, upper, lower, b.forward, side).end, way.lies, fallen->loose);
        if (held) {
            const Limb was = stand(target);
            at = folded_leg(hip, between(target, was.end, held), upper, lower, b.forward, side);
            // Its knee goes from where the stride had it.
            at = solve_limb(hip, at.end, between(at.joint, was.joint, held)-hip, upper, lower, KNEE_FLEXION);
        } else at = folded_leg(hip, target, upper, lower, b.forward, side);
        const Tilt tip = ankle_tilt(at.joint-at.end, b.forward, side, fallen->level); const double shin = shin_pitch(b.forward);
        // Toes half pointed once nothing presses on the sole. (One reaching for the ball is not on its stride.)
        const double own = given(way.pitch) ? way.pitch+(way.on_shin ? shin : 0) : tip.pitch;
        pitch = tip.pitch+held*(own-tip.pitch)+fallen->loose*(shin-ANKLE_PLANTARFLEXION/2-tip.pitch);
        roll = tip.roll*(1-held)*(1-fallen->loose);
    } else {
        at = stand(target);
        if (way.turf) {
            const Limb set = folded_leg(hip, between(at.end, way.lies, way.turf), upper, lower, b.forward, side);
            at = solve_limb(hip, set.end, between(at.joint, set.joint, way.turf)-hip, upper, lower, KNEE_FLEXION);
        }
        const Tilt tip = ankle_tilt(at.joint-at.end, b.forward, side);
        pitch = tip.pitch; roll = tip.roll;
        if (given(way.pitch)) {
            // A boot keeps the pitch its gait gives it, but for its share in an action.
            double own = way.pitch, edge = 0;
            if (way.on_shin) own += shin_pitch(toes);
            else {
                // Leaning further than the ankle rolls, the shin tips the boot onto its edge, less as the heel comes up and the toes lie flat.
                edge = way.share*square(std::max(0., 1+std::min(0., own)/HEEL_LIFTS))*ankle_tilt(at.joint-at.end, toes, side, 0).roll;
                if (std::abs(edge) > 1e-9) at = stand(on_edge(shape, at.end, toes, own, edge));
            }
            pitch += way.share*(own-pitch); roll = roll*(1-way.share)+edge;
            pitch += way.turf*(way.sole-pitch);
        }
    }
    leg.knee = at.joint; leg.ankle = at.end;
    fit_boot(shape, at.end, toes, pitch, roll, ground, leg.boot);
    return leg;
}

// Where each arm goes for: what its hands are at, the turf in a slide or a fall.
void set_reaches(const Posed &b, const Upper &u, const Leg legs[2], const Build &build, double shift, Reaching out[2])
{
    const Person &p = b.p; const Dive &d = p.dive; const double h = p.height; const V3 here = raised(p.at, 0), hip = raised(p.at, b.hip_centre());
    for (Side side : {LEFT, RIGHT}) {
        const Arm &a = p.arms[side];
        out[side] = {here+b.own(a.goal), a.share, a.bar ? a.bar : NONE, here+b.own(a.elbow), here+b.own(a.wrist)};
    }
    if (!d.given()) return;
    if (d.folds() && b.laid > 0) {
        // The hand on the folded side goes to the turf beside and behind it.
        const Side side = other(d.leading()); const V2 outward = -sign(side)*b.right;
        const V3 lying = b.slid(shoulder_joint(u, side, h)-hip); const bool rises = p.time > d.rising_at(); const double high = rises ? HIP_CENTRE+shift/h : (1-b.laid)*HIP_CENTRE+b.laid*SLIDE_HIP;
        // Once its shoulder is no higher than its elbow is long, it lies on its forearm.
        const double over = lying.z+high*h-build.radius[UPPER];
        const double wide = std::max(SLIDE_HAND, std::sqrt(std::max(0., UPPER_ARM*UPPER_ARM-square(over/h)))+(over < UPPER_ARM*h ? FOREARM : 0))*h;
        const V3 down = hip+b.slid(raised(flat(lying)+wide*outward, (WRIST_OFF-high)*h), true);
        const double low = SLIDE_TRUNK[0], leant = share((d.recline-low)/(SLIDE_TRUNK[1]-low)+.5);
        for (Side arm : {LEFT, RIGHT}) {
            // Out wide for balance, high on the free side.
            const V3 balance = u.arm[arm][0]+raised((-sign(arm)*h*SLIDE_ARM[0])*b.right+(h*SLIDE_ARM[1])*b.forward, arm != side ? SLIDE_ARM[2]*h : 0);
            Reaching &r = out[arm]; const double lies = rises ? 1-d.up(p.time, .5, .9) : b.laid, wards = arm == side || !given(r.share) ? 0 : r.share;     // (it leans on the other)
            const V3 to = wards ? between(balance, r.to, wards) : balance;
            r = {arm == side ? between(balance, down, leant+(1-leant)*d.up(p.time, 0, .4)) : to, std::max(wards, lies), NONE, {}, {}};
        }
    }
    if (!d.falls || !p.strides()) return;
    Falling hands[2];
    fall_arms(b, u, legs, shift, false, hands);
    for (Side side : {LEFT, RIGHT}) {
        Reaching &r = out[side]; const double held = given(r.share) ? r.share : 0, total = held+hands[side].share;
        if (!total) continue;
        // Folded as a bar, it opens as it goes to the turf.
        r.to = given(r.share) ? between(r.to, hands[side].to, hands[side].share/total) : hands[side].to;
        r.share = std::max(held, hands[side].share); r.bar *= held/total;
    }
}

template <class F> void each_bone(Solid &s, F change)   // (bone, whether of a leg, how far it goes back as the trunk is bent, of what the chest does)
{
    change(s.head, false, 1.8); change(s.neck, false, 1.4);
    for (Half &half : s.side) {
        for (Bar &part : half.boot) change(part, true, 0.);
        change(half.shin, true, 0.); change(half.thigh, true, 0.); change(half.upper, false, 1.); change(half.fore, false, 1.); change(half.hand, false, 1.);
    }
    change(s.trunk[0], false, .5); change(s.trunk[1], false, .5); change(s.trunk[2], false, 1.); change(s.trunk[3], false, 1.); change(s.shoulders, false, 1.);
}
// How high above the turf a bone's end lies when it rests there: no stud holds a body up, it sinks in.
double rests(const Bar &bone, int end) { return bone.radius == STUD_TIP ? -FAR : bone.radius+(end ? -1 : 1)*bone.taper; }

struct Asking { bool turned; Falling *wanted = nullptr; V3 *aside = nullptr; };
Solid solid(const Posed &b, Asking ask);

// The lift that takes a body out of the ground, once turned as its dive has it. The arms of a fallen one give way instead of lifting it.
double clear_of_turf(const Posed &b, Solid &s, double hip, bool turn)
{
    double ground = -FAR; const V3 centre = raised(b.p.at, hip);
    each_bone(s, [&](Bar &bone, bool leg, double) {
        for (int end : {0, 1}) {
            V3 &at = end ? bone.other : bone.one;
            V3 v = at-centre; v = b.p.dive.slide() && !leg ? b.slid(v) : b.rotated(v, b.p.time);
            if (turn) at = centre+v;
            const bool shoulder = !end && (&bone == &s.side[LEFT].upper || &bone == &s.side[RIGHT].upper), arm = &bone >= &s.side[LEFT].boot[0] && !leg && &bone < &s.trunk[0] && !shoulder;
            if (!arm || !b.p.dive.falls) ground = std::max(ground, rests(bone, end)-hip-v.z);
        }
    });
    return ground;
}

// The height a dive, not a fall, adds to the standing body: flight, then lying on the turf.
double lies_at(const Posed &b, double ground)
{
    const Dive &d = b.p.dive;
    if (!d.slides && b.p.time < d.landing_at) {
        const double t = b.p.time-d.launched_at;
        return t < 0 ? 0 : d.speed*t-GRAVITY*t*t/2;
    }
    if (!d.slide() || ground >= 0 || b.p.time >= d.landing_at) return ground;
    // In mid-stride, it drops to the turf first.
    const double t = b.p.time-d.launched_at, rise = b.p.gait.rises() ? b.p.gait.rise.v : 0;
    return std::max(ground, std::min(0., (rise+d.speed)*t-GRAVITY*t*t/2));
}

Solid falling_trunk(const Posed &b, const Upper &u, const Build &build)
{
    // (Before its arms are placed: the layout's own.)
    V3 shoulders[2]; Solid s;
    for (Side side : {LEFT, RIGHT}) shoulders[side] = 2*u.arm[side][1]-2*u.arm[side][2]+u.hand[side];
    trunk_bones(u, shoulders[LEFT], shoulders[RIGHT], b.p.height, build, s);
    return s;
}

Build own_build(const Person &p) { const double norm[] = {1, 1, 1, 1}; return Build(p.height, p.mass, p.strides() ? p.gait.style.limbs : norm); }

} // namespace

double grounded_shift(const Posed &b)
{
    if (b.p.dive.falls) return fall_shift(b, falling_trunk(b, upright(b, standing(b, true)), own_build(b.p)));
    if (!b.p.dive.slides && b.p.time < b.p.dive.landing_at) return lies_at(b, 0);
    if (!b.p.connected) {
        const Layout s = layout({raised(b.p.at, 0), b.forward, b.p.height, b.p.lean, 0, NONE, {0, 0}}); double ground = -FAR; const V3 hip = raised(b.p.at, b.hip_centre());
        for (int i = 0; i < LAYOUT; i++) ground = std::max(ground, s.radius[i]-hip.z-b.rotated(s.at[i]-hip, b.p.time).z);
        return lies_at(b, ground);
    }
    Person plain = b.p;
    plain.acts = Acts();
    if (!plain.dive.slide()) plain.dive.launched_at = NONE;
    Solid s = solid(Posed(plain), {false});
    return lies_at(b, clear_of_turf(b, s, b.hip_centre(), false));
}

namespace {

Solid solid(const Posed &b, Asking ask)
{
    const Person &p = b.p; const Dive &d = p.dive; const double h = p.height; const bool fallen = d.given() && d.falls && p.strides();
    const Standing s = standing(b, true); const Build build = own_build(p);
    Upper u = upright(b, s);
    const double shift = fallen ? fall_shift(b, falling_trunk(b, u, build)) : d.given() && d.slide() && p.time > d.rising_at() ? (SLIDE_HIP-HIP_CENTRE)*h*d.hips(p.time) : 0;
    V3 ankles[2]; FootWay ways[2]; Leg legs[2];
    place_feet(b, s, shift, ankles, ways);
    double ground = p.strides() ? 0 : p.jump.height(p.time);
    if (!(ground > 0)) ground = 0;
    if (d.given() && d.slide()) ground -= b.laid*FOOT*h;        // laid out, the turf is no longer under its soles
    Fallen falls;
    if (fallen) falls = {d.angle(p.time)*dot(b.forward, d.direction), std::max(0., 1-5*std::abs(b.laid)), d.loose(p.time)};
    for (Side side : {LEFT, RIGHT}) legs[side] = place_leg(b, side, ankles[side], ways[side], fallen ? &falls : nullptr, ground, d.given() ? 0 : b.m.pelvis.y);
    if (ask.wanted) { fall_arms(b, u, legs, shift, true, ask.wanted); return {}; }

    // The gait swings the arms unless an action is using the hands, the way the trunk is turned into a curve, not as their own
    // swing and a look round turn it.
    Swing swing[2]; Reaching reaches[2]; Joints arms[2];
    const bool swings = p.strides() && !given(p.acts.limbs[2].x) && !given(p.acts.limbs[3].x);
    if (swings) arm_swing(p.gait, h, swing);
    const V2 front = p.strides() ? heading(p.facing+trunk_turn(p.gait)) : b.forward;
    set_reaches(b, u, legs, build, shift, reaches);
    for (Side side : {LEFT, RIGHT}) {
        V3 aside = given(p.aside[side].x) ? b.own(p.aside[side]) : V3{NONE, 0, 0};
        arms[side] = place_arm(u, side, h, front, swings ? swing+side : nullptr, reaches[side], aside);
        if (ask.aside) ask.aside[side] = {dot(flat(aside), b.forward), -dot(flat(aside), b.right), aside.z};
    }
    if (fallen) tuck_head(b, u);
    Solid out = bones(u, legs, arms, h, build);

    if (ask.turned && d.given() && d.launched_at <= p.time && p.time < d.ready_at()) {
        // The whole body moves out of the ground, its bones as long as they were: clipping each by itself would fold its limbs.
        const double falls = d.falls ? fall_shift(b, out) : 0, flies = d.falls || d.slide() ? 0 : grounded_shift(b), ground = clear_of_turf(b, out, b.hip_centre(), true);
        const V3 up = {0, 0, std::max(ground, d.falls ? falls : d.slide() ? lies_at(b, ground) : flies)};
        each_bone(out, [&](Bar &bone, bool, double) { bone.one = bone.one+up; bone.other = bone.other+up; });
        if (d.falls) for (Side side : {LEFT, RIGHT}) {
            Half &half = out.side[side]; const auto way = [&](V3 v) { return flat(b.rotated(v, p.time)); };
            const V2 lies = 2*way(raised(-sign(side)*b.right+.5*b.forward, -.3));      // out, a little in front and down its side
            const Joints arm = laid_flat(joints(out, side), std::max(rests(half.upper, 1), rests(half.fore, 0)), std::max(rests(half.fore, 1), half.hand.radius), lies);
            half.upper.other = half.fore.one = arm.elbow; half.fore.other = half.hand.one = half.hand.other = arm.wrist;
        }
    }
    if (ask.turned) each_bone(out, [&](Bar &bone, bool, double share) {      // hips stay, the belly goes half as far as the chest and the head further
        const V3 by = raised(share*p.bent, 0); bone.one = bone.one+by; bone.other = bone.other+by;
    });
    for (Side side : {LEFT, RIGHT}) {
        Half &half = out.side[side];
        half.hand = place_hand(joints(out, side), side, h, b.forward, half.hand.radius, p.wrists[side]);
    }
    return out;
}

// Without a connected body: the layout's spheres, moved as actions and dives have them.
Layout spheres(const Posed &b, bool turned)
{
    const Person &p = b.p; const Dive &d = p.dive; const Standing s = standing(b, true); Layout out = layout(s);
    for (Side side : {LEFT, RIGHT}) {
        V3 *half = out.at+1+13*side;
        if (given(p.acts.limbs[side].x)) for (int i : {0, 1}) half[i] = half[i]+b.own(p.acts.limbs[side]);
        if (given(p.acts.limbs[2+side].x)) half[9] = half[9]+b.own(p.acts.limbs[2+side]);
    }
    if (!turned) return out;
    if (d.given() && d.launched_at <= p.time && p.time < d.ready_at()) {
        const V3 hip = raised(p.at, b.hip_centre()); double ground = -FAR; int n = 0;
        for (V3 &at : out.at) {
            const int part = n ? (n-1)%13 : 6;
            at = hip+(d.slide() && part > 5 ? b.slid(at-hip) : b.rotated(at-hip, p.time)); ground = std::max(ground, out.radius[n++]-at.z);
        }
        const double shift = d.slide() ? lies_at(b, ground) : grounded_shift(b);
        for (int i = 0; i < LAYOUT; i++) out.at[i].z = std::max(out.radius[i], out.at[i].z+shift);
    }
    for (int i = 0; i < LAYOUT; i++) {
        const int part = i ? (i-1)%13 : -1; const double share = part < 0 ? 1.8 : part < 6 ? 0 : part == 10 || part == 11 ? .5 : 1;
        out.at[i] = out.at[i]+raised(share*p.bent, 0);
    }
    return out;
}

}

Solid solid(const Posed &b, bool turned) { return solid(b, Asking{turned}); }

void lay_out(Body &body, bool turned)
{
    // (A limb put aside by what is not a number would be held to its joints' range, and look sound.)
    const Person &p = body.person; const Posed b(p); double sum = p.velocity.x+p.velocity.y+b.rises;
    for (const V3 &a : p.aside) if (given(a.x) || given(a.y) || given(a.z)) sum += a.x+a.y+a.z;
    if (p.connected) {
        body.solid = solid(b, {turned, nullptr, body.aside}); body.many = BONES;
        for (int i = 0; i < BONES; i++) { const Bar &bone = bars(body.solid)[i]; body.rod[i] = rod(middle(bone.one, bone.other), .5*(bone.one-bone.other), bone.radius, bone.taper); }
    } else {
        const Layout s = spheres(b, turned); body.many = LAYOUT;
        for (int i = 0; i < LAYOUT; i++) body.rod[i] = rod(s.at[i], {0, 0, 0}, s.radius[i], 0);
    }
    for (int i = 0; i < body.many; i++) { const Rod &r = body.rod[i]; sum += r.centre.x+r.centre.y+r.centre.z+r.axis.x+r.axis.y+r.axis.z+r.radius+r.taper; }
    if (!std::isfinite(sum)) throw BAD_PART;
}

void within_reach(const Player &p, double time, bool connected)
{
    const Command &c = p.command;
    if (!c.at(time) || c.kind == LEAN) return;
    const double amount = c.kind == PLAIN ? 0 : 1-std::abs(2*(time-c.ready_at)/c.sweeps[0].lasts-1), h = p.height, t = time-p.jump.launched_at; const bool flies = p.airborne(time);
    V2 lean = (given(p.pose.lean.x) ? p.pose.lean : V2{0, 0})+amount*c.lean;
    if (connected) lean = bounded_lean(lean);
    const V2 forward = heading(p.at.facing); const double z = (flies ? std::max(0., p.jump.height(time)) : 0)+(connected ? BOOT_SOLE : 0), rises = flies ? p.jump.speed-GRAVITY*t : 0;
    const Standing stance = {raised(p.place(), z), forward, h, lean, amount*c.crouch, NONE, {0, 0}};
    const Layout s = layout(stance);
    const V3 *path = c.path;
    for (const Sweep &sweep : c.sweeps) if (given(sweep.limb)) {
        const int count = int(sweep.points);
        if (!sweep_fits(stance, s, int(sweep.limb), path, count, sweep.lasts, rises)) throw OUT_OF_REACH;
        path += count;
    }
}

bool sweep_fits(const Standing &stance, const Layout &body, int limb, const V3 *path, int count, double duration, double rises)
{
    const V2 forward = stance.forward, right = rightwards(forward);
    const int half = 1+13*(limb%2);
    const bool foot = limb < 2;
    const double h = stance.height, part = duration/(count-1);
    const V3 anchor = foot ? stance.origin+raised((limb ? .095*h : -.095*h)*right, .55*h) : body.at[half+6];
    const double reach = (foot ? .55 : .40)*h;
    for (int i = foot ? half : half+9; i < (foot ? half+2 : half+10); ++i) {
        for (int k = 0; k < count; ++k) {
            const V3 at = body.at[i]+raised(path[k].x*forward+path[k].y*right, path[k].z);
            if (apart(at, anchor) > reach+1e-12 || at.z+rises*k*part < body.radius[i]-1e-12) return false;
        }
    }
    return true;
}

static_assert(sizeof(Standing) == 12*sizeof(double) && sizeof(Layout) == 4*LAYOUT*sizeof(double));
extern "C" void physics_standing_layout(const Standing &body, Layout &out) { out = layout(body); }

// Every part: middle, axis (to the end nearer the trunk), radius, taper; then how fast the body rises, and its limbs' own swings.
extern "C" int physics_body(const Player &p, double time, bool connected, bool acting, bool turned, double *out)
{
    static thread_local Body body;
    try { body.made = false; pose(body, p, time, turned, connected, acting); } catch (Trouble trouble) { return trouble; }
    for (int i = 0; i < body.many; i++) std::memcpy(out+8*i, &body.rod[i], 8*sizeof(double));
    out[8*body.many] = Posed(body.person).rises; std::memcpy(out+8*body.many+1, body.person.acts.swings, sizeof body.person.acts.swings);
    return FINE;
}

// A falling player's hands a tick later: on their way to where each is wanted, round the shoulder, no faster than arms go.
void hands_led(const Player &p, double time, double dt, V3 out[2])
{
    const Person person(p, time, true); const Posed b(person); Falling hands[2];
    solid(b, {true, hands});
    for (Side side : {LEFT, RIGHT}) {
        const V3 way = hands[side].to-hands[side].from, was = p.dive.hands[side]; V3 to = in_front({dot(flat(way), b.forward), -dot(flat(way), b.right), way.z}, side);
        if (given(was.x)) {
            const double near = std::max(1e-6, size(was)), far = std::max(1e-6, size(to)); const V3 one = (1/near)*was; V3 other = (1/far)*to;
            const auto turn = [&] { return std::acos(std::clamp(dot(one, other), -1., 1.)); };
            // Right behind where it is, the way round is by the front.
            if (turn() > 3) other = {1, 0, 0};
            const double angle = turn(), share = std::min(1., GIVE_SPEED*dt/std::max(1e-9, size(V2{angle*(near+far)/2, far-near})));
            if (share < 1 && angle > 1e-6 && angle < PI-1e-6)
                to = ((near+share*(far-near))/std::sin(angle))*(std::sin((1-share)*angle)*one+std::sin(share*angle)*other);
        }
        out[side] = in_front(to, side);
    }
}

// Where a fallen body's ankle lies from its hip: ahead, up.
extern "C" void physics_lying_leg(const Player &p, bool right, double time, double *out)
{
    const Person person(p, time, true); const V2 ankle = lying_leg(Posed(person), right ? RIGHT : LEFT).ankle;
    out[0] = ankle.x; out[1] = ankle.y;
}

extern "C" double physics_grounded_shift(const Player &p, double time, bool connected) { const Person person(p, time, connected); return grounded_shift(Posed(person)); }
