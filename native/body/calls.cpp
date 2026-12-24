// What Python asks of the stride. Every question is one row of numbers: the gait, the body's place, velocity, heading and
// height, then what that question needs besides (``w``); NaN for whatever is not given.
#include "body/gait.hpp"
#include "constants.hpp"
#include <cstring>

namespace {

struct Asked { Gait gait; V2 at, velocity; double facing, height, w[24]; };
static_assert(GAIT == 141 && sizeof(Wishes) <= sizeof(Asked::w));

Moment moment(const Asked &a) { return Moment(a.gait, a.at, a.velocity, a.facing, a.height); }
void give(double *out, V2 v) { out[0] = v.x; out[1] = v.y; }
void give(double *out, V3 v) { out[0] = v.x; out[1] = v.y; out[2] = v.z; }
void give(double *out, const Gait &gait) { std::memcpy(out, &gait, sizeof gait); }
Side side(double which) { return which ? RIGHT : LEFT; }
const V2 *point(const double *w) { return given(*w) ? reinterpret_cast<const V2 *>(w) : nullptr; }

}

#define ASKED(name) extern "C" void body_##name(const Asked &a, double *out)

ASKED(step_gait)
{
    Wishes wishes;
    std::memcpy(&wishes, a.w+2, sizeof wishes);
    give(out, step_gait(a.gait, a.at, a.velocity, a.facing, a.height, a.w[0], a.w[1], wishes));
}
ASKED(steady_gait) { give(out, steady_gait(a.at, a.velocity, a.facing, a.height, a.w[0], a.w[1], a.gait.style)); }
ASKED(rate) { const Moment m = moment(a); out[0] = given(a.w[0]) ? m.rate(side(a.w[0])) : m.rate(); }
ASKED(pelvis) { give(out, moment(a).pelvis); }
// The reach of its steps for the way it goes; and of a contact: the share before the hip is over the foot, how hard the body
// brakes, how a landing foot shifts with its lean, how far a run has it below mid-flight.
ASKED(reach) { out[0] = heading_style(a.gait.style, a.velocity, a.facing).reach; }
ASKED(contact) { const Moment m = moment(a); out[0] = m.share; out[1] = m.slowing; give(out+2, m.shift); out[4] = bounce(m); }
// Of a boot at the body's place, heading its way, under a hip: ``w``.
ASKED(roll_ankle) { give(out, Boot(a.at, a.facing, a.height).ankle(a.w[0])); }
ASKED(stance_pitch) { out[0] = Reach(Boot(a.at, a.facing, a.height), {a.w[0], a.w[1]}, full_leg(a.height)).pitch(a.w[2]); }
ASKED(heel_up) { out[0] = heel_up(a.w[3], {a.w[0], a.w[1], a.w[2]}, Boot(a.at, a.facing, a.height)); }
ASKED(foot_yaw) { out[0] = foot_yaw(a.gait, side(a.w[0]), a.facing); }
ASKED(pelvis_drop) { out[0] = moment(a).drop(a.w[0]); }
ASKED(foot_point) { give(out, foot_point(moment(a), side(a.w[0]))); }
ASKED(gait_foot)
{
    const Ankle ankle = gait_foot(moment(a), side(a.w[0]), a.w[1], a.w[2]);
    give(out, ankle.at); out[3] = ankle.pitch; out[4] = ankle.bend;
}
ASKED(landing_point) { give(out, moment(a).landing(side(a.w[0]), a.w[1])); }
ASKED(within_reach) { give(out, within_reach(moment(a), side(a.w[0]), {a.w[1], a.w[2]}, a.w[3])); }
ASKED(meeting_rise) { out[0] = meeting_rise(moment(a), side(a.w[0])); }
ASKED(rising_speed) { out[0] = rising_speed(moment(a)); }
ASKED(stance_left) { out[0] = stance_left(moment(a)); }
ASKED(turned_over) { out[0] = turned_over(moment(a), a.w[0], a.w[1]); }
ASKED(footing) { out[0] = footing(moment(a), {a.w[0], a.w[1]}, point(a.w+2)); }
ASKED(foothold) { out[0] = foothold(moment(a), side(a.w[0]), {a.w[1], a.w[2]}, point(a.w+3), a.w[5]); }
ASKED(leg_gives) { out[0] = leg_gives(moment(a), side(a.w[0]), {a.w[1], a.w[2]}, a.w[3], a.w[4], a.w[5], a.w[6], point(a.w+7)); }
ASKED(left_at) { give(out, left_at(moment(a), side(a.w[0]), a.w[1])); }
ASKED(catch_foot) { give(out, catch_foot(a.gait, moment(a), side(a.w[0]), {a.w[1], a.w[2]}, a.w[3], given(a.w[4]) ? a.w+4 : nullptr)); }

// Each swinging foot still on its way to where it was going to land, as a knock changes the body's velocity to ``w``.
ASKED(knocked)
{
    Gait before = a.gait, after = a.gait; const V2 velocity = {a.w[0], a.w[1]};
    before.style = heading_style(a.gait.style, a.velocity, a.facing); after.style = heading_style(a.gait.style, velocity, a.facing);
    const Moment m(before, a.at, a.velocity, a.facing, a.height), n(after, a.at, velocity, a.facing, a.height);
    Gait gait = a.gait;
    for (Side side : {LEFT, RIGHT}) if (Foot &foot = gait.feet[side]; !foot.planted()) {
        auto aim = [&](const Moment &now) { const double rate = now.rate(side); return now.landing(side, rate ? (foot.land-gait.phase)/rate : 0.); };
        foot.astray = foot.astray+aim(m)-aim(n);
    }
    give(out, gait);
}

// A swinging foot now going to land ``aside`` of where its stride puts it; where that is, and how much of the way there it gets.
ASKED(steered)
{
    const Side which = side(a.w[0]); const Moment m = moment(a); const double rate = m.rate(which);
    const double left = rate ? std::max(0., a.gait.feet[which].land-a.gait.phase)/rate : 0., settles = SWING_CORRECTION*left;
    Gait gait = a.gait; Foot &foot = gait.feet[which]; foot.aside = {a.w[1], a.w[2]};
    Moment n = m; n.gait = &gait;
    const V2 was = m.landing(which, left), to = n.landing(which, left)-foot.astray;
    foot.astray = was-to;
    give(out, gait); give(out+GAIT, to); out[GAIT+2] = 1-(1+settles)*std::exp(-settles);
}

// How far the foot that landed since is from where the body's velocity needs it, over what it was already astray by (body/landing.py).
ASKED(landed_short)
{
    const Side which = side(a.w[0]); const Moment m = moment(a); const Foot &foot = a.gait.feet[which]; V2 aim, after;
    const double since = given(foot.landed) ? a.w[1]-foot.landed : 0., stride = m.speed ? m.time.duty*m.time.period*m.share : FAR;
    m.to(a.at-since*a.velocity).landing_aim(which, 0, aim, after);
    give(out, aim-foot.anchor+(stride ? std::max(0., 1-1/(a.w[2]*stride)) : 0.)*V2{a.w[3], a.w[4]});
}
