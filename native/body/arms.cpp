#include "body/upper.hpp"
#include "constants.hpp"

V3 shoulder_joint(const Upper &u, Side side, double height)
{
    // Above the layout's shoulder along the trunk's own axis (so its lean carries it) and, like the thighs, further in.
    return u.arm[side][0]+(SHOULDER-ARM_SPHERE)*height*trunk_axis(u)+(sign(side)*(LAYOUT_SHOULDER-SHOULDER_JOINT)*height)*unit(u.chest[RIGHT]-u.chest[LEFT]);
}

static Arms angles(const Gait &gait, double height)
{
    if (given(gait.arms.at[0])) return gait.arms;
    Wave waves[4]; Arms arms;
    arm_waves(gait, height, waves);
    for (int i = 0; i < 4; i++) arms.at[i] = waves[i].at(gait.phase);
    return arms;
}

void balance_arms(const Gait &gait, double height, double out[2])
{
    const double speed = size(gait.velocity), limit = std::tan(25*PI/180);
    const double ahead = std::tan(gait.lean.x-timing(speed, height, gait.style).running*RUNNING_LEAN), sideways = -std::tan(gait.lean.y);      // to its left
    // Turning on the spot, they fly out with the turn.
    const double round = on_the_spot(speed)*gait.spin/FULL_SPIN;
    const double turning = std::min(1., std::max(std::abs(sideways)/limit, std::abs(round))), stopping = share(-ahead/std::tan(-BRAKING_LEAN));
    // Braking, the arm ahead comes out further than the one behind (estimate).
    const Arms arms = angles(gait, height); const double split = .5*std::clamp((arms.at[0]-arms.at[1])/(2*RUN_SWING), -1., 1.);
    const Side inside = sideways+limit*round > 0 ? LEFT : RIGHT;
    for (Side side : {LEFT, RIGHT})
        out[side] = BALANCE_ARM*gait.style.arm_balance*std::min(1., std::max((side == inside ? .4 : 1)*turning, .6*stopping*(1+sign(side)*split)));
}

// Lift, how much higher the left, bend and ahead of the arms in one jump: the player's own way, and off it by chance the more
// the less ``control`` (0-1) it has. No two of its jumps are alike.
void jump_arms(const Style &style, std::uint64_t luck, double control, double air[4])
{
    const double own[4] = {style.air_lift, style.air_uneven, style.air_bend, style.air_ahead};
    for (int i = 0; i < 4; i++) {
        const double far = mix(luck), way = mix(luck);
        air[i] = own[i]+(1-control)*AIR_MESS[i]*std::clamp(std::sqrt(-2*std::log(1-far))*std::cos(TAU*way), -2., 2.);
    }
    air[0] = std::clamp(air[0], AIR_LIFT[0], AIR_LIFT[1]); air[2] = std::clamp(air[2], AIR_BEND[0], AIR_BEND[1]);
}

void arm_swing(const Gait &gait, double height, Swing swing[2])
{
    const Style &style = gait.style; const Arms arms = angles(gait, height);
    double at[2] = {arms.at[0], arms.at[1]}, elbow[2] = {arms.at[2], arms.at[3]}, out[2], size = 0, bent = 0;
    balance_arms(gait, height, out);
    const double ahead = gait.thrown[0], aside = gait.thrown[1], round = gait.thrown[2];
    if (ahead || aside || round) {
        // In a jump (``aloft``) they are held in its own way, else thrown out against the fall.
        const bool own = given(gait.air[0]);
        const double lift = own ? gait.air[0] : style.air_lift, higher = own ? gait.air[1] : style.air_uneven, bend = own ? gait.air[2] : style.air_bend,
            before = own ? gait.air[3] : style.air_ahead, up = gait.rises() ? gait.rise.v : 0., aloft = gait.aloft;
        const double raise = ahead < 0 ? 0 : lift, forward = ahead < 0 ? ARMS_BACK : before+AIR_SWING*std::clamp(up/AIR_SPEED, -1., 1.);
        size = std::min(1., std::hypot(ahead, aside));
        const double away = THROWN_ARMS[0]+aloft*(raise-THROWN_ARMS[0]), near = THROWN_ARMS[1]+aloft*(raise-THROWN_ARMS[1]);
        // 1: thrown to its left, or its right arm ahead.
        const double right_share = (1-std::clamp((aside+round)/std::sqrt(ahead*ahead+aside*aside+round*round), -1., 1.))/2;
        const double both = aloft*size*(.5+.5*std::abs(ahead)), over = std::max(0., -ahead);
        bent = ahead > 0 ? aloft : 0;                   // in a jump the elbows stay bent, the forearms in front
        for (Side side : {LEFT, RIGHT}) {
            const double share = side == LEFT ? 1-right_share : right_share;
            out[side] = std::max(out[side], size*(near+share*(away-near)));
            if (ahead > 0) out[side] += sign(side)*size*aloft*higher/2;
            at[side] = std::max(SHOULDER_FLEXION[0], at[side]+both*(forward-at[side])+THROWN_ARMS[2]*(1-aloft)*std::clamp(over+sign(side)*round, -1., 1.));
            // Thrown out, an arm straightens as far as it goes.
            elbow[side] += size*(bent*(bend-elbow[side])-(1-bent)*.6*std::min(1., 2*share)*elbow[side]);
        }
    }
    // Held out, the forearm goes with the upper arm rather than hang from it.
    for (Side side : {LEFT, RIGHT}) swing[side] = {at[side], elbow[side], style.arm_width*(1-size), style.shoulder_width+out[side], (1-size*bent)*out[side]};
}

namespace {

// A bone, from its joint, a share of the way from one way it points to another: at an even rate, however far apart the two are.
V3 turned(V3 a, V3 b, double share)
{
    const double turn = std::acos(std::clamp(dot(a, b)/size(a)/size(b), -1., 1.)), s = std::sin(turn);
    if (s < 1e-3) return turn < 1 ? between(a, b, share) : share < .5 ? a : b;
    return (std::sin((1-share)*turn)/s)*a+(std::sin(share*turn)/s)*b;
}

// One arm of a body, its shoulder where it is.
struct Placing {
    const Upper &u; Side side; V2 forward; V3 shoulder, up, ahead, out; double upper, lower, radius[2];

    Placing(const Upper &u, Side side, double height, V2 forward)
        : u(u), side(side), forward(forward), shoulder(shoulder_joint(u, side, height)), up(trunk_axis(u)), ahead(raised(forward, 0)), out(raised(sign(side)*leftwards(forward), 0)),
          upper(UPPER_ARM*height), lower(FOREARM*height), radius{.085*height, .09*height} {}

    bool allowed(V3 elbow) const
    {
        const Angles a = hip_angles(shoulder, elbow, forward, side, 0);
        return SHOULDER_FLEXION[0] <= a.flexion && a.flexion <= SHOULDER_FLEXION[1] && a.abduction >= SHOULDER_ABDUCTION;
    }

    // Whether a hand is out of the trunk.
    bool clear(V3 p) const
    {
        for (Side s : {LEFT, RIGHT}) if (apart(p, u.torso[s][0]) <= radius[0] || apart(p, u.torso[s][1]) <= radius[0] || apart(p, u.chest[s]) <= radius[1]) return false;
        return true;
    }

    Limb swung(const Swing &swing) const
    {
        const V3 front = unit(across(ahead, up)), aside = sign(side)*cross(up, front);      // square to the trunk however it leans, or the arm would change length
        auto way = [&](double angle) { return std::sin(angle)*front-std::cos(angle)*up; };
        const V3 elbow = shoulder+upper*(std::cos(swing.out)*way(swing.shoulder)+std::sin(swing.out)*aside);
        const V3 reach = std::cos(swing.fore_out)*way(swing.shoulder+swing.elbow)+std::sin(swing.fore_out)*aside;
        // A forearm carried forward turns in towards the midline by the arm width; hanging, it stays by the side.
        auto hand = [&](double in) { return elbow+lower*unit(std::cos(in)*reach-std::sin(in)*aside); };
        const double in = swing.turned_in*std::max(0., std::sin(swing.shoulder+swing.elbow));
        V3 wrist = hand(in);
        if (in && !clear(wrist)) {
            // The hand comes in only as far as the trunk lets it.
            double low = 0, high = in;
            for (int i = 0; i < 14; i++) { const double mid = (low+high)/2; (clear(hand(mid)) ? low : high) = mid; }
            wrist = hand(low);
        }
        return {elbow, wrist};
    }

    Limb towards(V3 target, V3 bend) const { return in_range(solve_limb(shoulder, target, bend, upper, lower, ELBOW_FLEXION)); }

    // Past its shoulder's range the whole arm turns back to the edge of it.
    Limb in_range(const Limb &arm) const
    {
        if (allowed(arm.joint)) return arm;
        const Angles a = hip_angles(shoulder, arm.joint, forward, side, 0); const double middling = (SHOULDER_FLEXION[0]+SHOULDER_FLEXION[1])/2;
        const double flexion = std::clamp(middling+wrapped(a.flexion-middling), SHOULDER_FLEXION[0], SHOULDER_FLEXION[1]), abduction = std::max(SHOULDER_ABDUCTION, a.abduction);
        const V3 was = (1/upper)*(arm.joint-shoulder), edge = std::cos(abduction)*std::sin(flexion)*ahead+std::sin(abduction)*out-V3{0, 0, std::cos(abduction)*std::cos(flexion)};
        const V3 fore = arm.end-arm.joint, both = was+edge, elbow = shoulder+upper*edge;
        return {elbow, elbow+fore-dot(fore, both)/std::max(1e-9, dot(both, both)/2)*both+2*dot(fore, was)*edge};
    }

    // To the layout's own hand. The resting elbow plane goes evenly with the wrist's direction, which is kept in front.
    Limb hanging(double height) const
    {
        const V3 rest = unit(u.arm[side][2]-shoulder), normal = unit(ahead+.35*rest);
        V3 delta = u.hand[side]-shoulder;
        delta = delta+std::max(0., .015*height-dot(delta, normal))*normal;
        const V3 axis = unit(delta), pole = across(out, rest);
        return towards(shoulder+delta, pole-dot(pole, axis)/(1+dot(rest, axis))*(rest+axis));
    }

    // Each bone turned from where it is carried to where the reach has it.
    Limb reaching(const Limb &carried, const Reaching &r) const
    {
        // Reaching out, the elbow hangs below the arm, a little out and back. That turns evenly with the arm wherever it
        // reaches, all but up behind the back, where no arm goes.
        const V3 to = r.to-shoulder, axis = (1/std::max(1e-9, size(to)))*to;
        auto way = [&](const double *v) { return v[0]*ahead+v[1]*out+V3{0, 0, v[2]}; };
        const V3 first = way(OUT_FRONT), pole = across(way(ELBOW_HANGS), first);
        Limb there = towards(r.to, pole-dot(pole, axis)/std::max(1e-3, 1+dot(first, axis))*(first+axis));
        if (given(r.bar)) {
            const V3 elbow = shoulder+turned(there.joint-shoulder, r.elbow-shoulder, r.bar);
            there = {elbow, elbow+turned(there.end-there.joint, r.wrist-r.elbow, r.bar)};
        }
        const V3 elbow = shoulder+turned(carried.joint-shoulder, there.joint-shoulder, r.share);
        return {elbow, elbow+turned(carried.end-carried.joint, there.end-there.joint, r.share)};
    }

    // The hand pushed out of the way of something, as far as the arm lets it. The elbow keeps to its side of the arm: its
    // plane turns evenly with the line from shoulder to hand.
    Limb moved(const Limb &arm, V3 aside) const
    {
        auto line = [&](V3 p) { const V3 v = p-shoulder; return (1/std::max(1e-9, size(v)))*v; };
        const V3 before = line(arm.end), hang = ELBOW_HANGS[0]*ahead+ELBOW_HANGS[1]*out+V3{0, 0, ELBOW_HANGS[2]};
        // A straight arm has no side for its elbow yet: pushed, it bends to hang.
        const V3 held = across(arm.joint-shoulder, before)+std::min(.1, size(aside))*across(hang, before);
        const V3 to = arm.end+aside, after = line(to);
        return towards(to, held-dot(held, after)/std::max(1e-3, 1+dot(before, after))*(before+after));
    }
};

}

static V3 turned_up(V3 bone, double least, V2 out)       // a bone from its joint, its far end no lower than ``least``
{
    if (bone.z >= least) return bone;
    const double length = size(bone), z = std::min(least, .999*length); const V2 way = flat(bone)+(z-bone.z)*out;
    return raised((std::sqrt(square(length)-z*z)/std::max(1e-9, size(way)))*way, z);
}

Joints laid_flat(const Joints &arm, double elbow, double wrist, V2 out)
{
    const V3 upper = turned_up(arm.elbow-arm.shoulder, elbow-arm.shoulder.z, out), at = arm.shoulder+upper;
    return {arm.shoulder, at, at+turned_up(arm.wrist-arm.elbow, wrist-at.z, out)};
}

Joints place_arm(const Upper &u, Side side, double height, V2 forward, const Swing *swing, const Reaching &reaching, V3 &aside)
{
    const Placing arm(u, side, height, forward);
    Limb at = swing ? arm.swung(*swing) : arm.hanging(height);
    if (given(reaching.share)) at = arm.reaching(at, reaching);
    if (given(aside.x)) { const V3 was = at.end; at = arm.moved(at, aside); aside = at.end-was; }
    return {arm.shoulder, at.joint, at.end};
}
