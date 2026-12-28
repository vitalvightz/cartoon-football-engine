#include "body/limbs.hpp"
#include "constants.hpp"

Limb solve_limb(V3 root, V3 target, V3 bend, double upper, double lower, double most)
{
    const V3 delta = target-root;
    const double distance = size(delta), both = upper*upper+lower*lower;
    const V3 axis = distance ? (1/distance)*delta : V3{0, 0, -1};
    const double least = std::sqrt(std::max(0., both+2*upper*lower*std::cos(most)));
    const double d = std::min(upper+lower, std::max(least, distance));
    V3 pole = bend-dot(bend, axis)*axis;
    double length = size(pole);
    if (length < 1e-12) {
        // Bent along itself: any way square to it will do, the squarest there is.
        const double x = std::abs(axis.x), y = std::abs(axis.y), z = std::abs(axis.z);
        const V3 way = x <= y && x <= z ? V3{1, 0, 0} : y <= z ? V3{0, 1, 0} : V3{0, 0, 1};
        pole = way-dot(way, axis)*axis;
        length = size(pole);
    }
    const double along = d ? (upper*upper-lower*lower+d*d)/(2*d) : 0.;
    const double sideways = std::sqrt(std::max(0., upper*upper-along*along));
    return {root+along*axis+(sideways/length)*pole, root+d*axis};
}

Angles hip_angles(V3 hip, V3 knee, V2 forward, Side side, double tilt)
{
    const V3 bone = knee-hip;
    const double ahead = dot(flat(bone), forward), left = dot(flat(bone), leftwards(forward));
    double out = left, z = bone.z;
    if (tilt) {
        const double c = std::cos(tilt), s = std::sin(tilt);
        out = left*c+bone.z*s; z = bone.z*c-left*s;
    }
    return {std::atan2(ahead, -z), std::atan2(sign(side)*out, std::sqrt(ahead*ahead+z*z))};
}

double reach_behind(double depth, double upper, double lower)
{
    const double thigh = -HIP_FLEXION[0], c = std::cos(thigh);
    // Deeper than the straight leg at that angle, the leg reaches its full
    // length before the hip's range (the knee never bends back).
    if (depth > (upper+lower)*c) return std::sqrt(std::max(0., square(upper+lower)-depth*depth));
    return upper*std::sin(thigh)+std::sqrt(std::max(0., lower*lower-square(depth-upper*c)));
}

namespace {

// The ankle kept below the hip and inside the ground it reaches, whose sides lean with the pelvis.
V3 leg_target(V3 hip, V3 target, double floor, double upper, double lower, V2 forward, double tilt)
{
    const V3 to = target-hip; const V2 left = leftwards(forward);
    const double z = std::max(floor-hip.z, std::min(-.35*upper, to.z)), aside = std::atan(.63);
    const double ahead = std::max(-reach_behind(-z, upper, lower), std::min(-REACH_AHEAD*z, dot(flat(to), forward)));
    const double across = std::max(-z*std::tan(tilt-aside), std::min(-z*std::tan(tilt+aside), dot(flat(to), left)));
    const double span = std::sqrt(ahead*ahead+across*across), reach = std::sqrt(std::max(0., square(upper+lower)-z*z));
    const double scale = span ? std::min(1., reach/span) : 1.;
    return raised(flat(hip)+(scale*ahead)*forward+(scale*across)*left, hip.z+z);
}

bool allowed(Angles a) { return HIP_FLEXION[0] <= a.flexion && a.flexion <= HIP_FLEXION[1] && HIP_ABDUCTION[0] <= a.abduction && a.abduction <= HIP_ABDUCTION[1]; }

}

Limb solve_leg(V3 hip, V3 target, double floor, double upper, double lower, V2 forward, Side side, V2 bend, double tilt)
{
    const V3 ankle = leg_target(hip, target, floor, upper, lower, forward, tilt);
    double way = NONE, off = 0;
    auto turned = [&](V3 at, double by) { return solve_limb(hip, at, raised(heading(way+by), 0), upper, lower, KNEE_FLEXION); };
    auto fits = [&](const Limb &leg) { return allowed(hip_angles(hip, leg.joint, forward, side, tilt)); };
    // The leg with its ankle ``at``, the hip turning the knee aside as little as its range asks; false if no turn of it does.
    auto stands = [&](V3 at, Limb &leg) {
        leg = solve_limb(hip, at, raised(bend, 0), upper, lower, KNEE_FLEXION);
        if (fits(leg)) return true;
        if (!given(way)) { way = std::atan2(bend.y, bend.x); off = wrapped(way-std::atan2(forward.y, forward.x)); }
        const double each = PI/36;
        for (int n = 1; n < 19; n++) for (double s : {1., -1.}) {
            const double step = n*each;
            if (std::abs(off+s*step) > std::max(HIP_ROTATION, std::abs(off)) || !fits(turned(at, s*step))) continue;
            double low = step-each, high = step;
            for (int i = 0; i < 12; i++) { const double mid = (low+high)/2; (fits(turned(at, s*mid)) ? high : low) = mid; }
            leg = turned(at, s*high);
            return true;
        }
        return false;
    };
    Limb found;
    if (stands(ankle, found)) return found;
    // Shorten the step towards a grounded stance, as little as lets the hip reach
    // it. (The first that is allowed on the way there: past it may lie more that are not.)
    const V3 rest = leg_target(hip, {hip.x, hip.y, floor}, floor, upper, lower, forward, tilt);
    double low = 0; Limb leg;
    int k = 15;
    while (k > 0 && !stands(rest+(k/16.)*(ankle-rest), found)) k--;
    if (k) low = k/16.;
    else found = solve_limb(hip, rest, raised(bend, 0), upper, lower, KNEE_FLEXION);
    double high = low+1/16.;
    for (int i = 0; i < 14; i++) {
        const double mid = (low+high)/2;
        if (stands(rest+mid*(ankle-rest), leg)) { low = mid; found = leg; } else high = mid;
    }
    return found;
}

V2 knee_way(V2 forward, V2 foot_forward)
{
    const double facing = std::atan2(forward.y, forward.x), to = wrapped(std::atan2(foot_forward.y, foot_forward.x)-facing);
    return heading(facing+std::max(-HIP_ROTATION, std::min(HIP_ROTATION, to)));
}

V2 bounded_lean(V2 lean)
{
    const double ahead = lean.x/((lean.x >= 0 ? 45 : 20)*PI/180), across = lean.y/(25*PI/180);
    return (1/std::max(1., std::sqrt(ahead*ahead+across*across)))*lean;
}

Limb folded_leg(V3 hip, V3 target, double upper, double lower, V2 forward, Side side)
{
    // Hip and knee are held within range one by one, so they change evenly wherever the foot is, beside or above the hip too.
    const V3 to = target-hip; const V2 out = sign(side)*leftwards(forward);
    const double away = std::clamp(std::asin(std::clamp(dot(flat(to), out)/(upper+lower), -.99, .99)), HIP_ABDUCTION[0], HIP_ABDUCTION[1]);
    const double c = std::cos(away), s = std::sin(away);
    double ahead = dot(flat(to), forward)/c, up = to.z/c;
    // A foot behind the body comes no higher than the hip, one in front no further round than 150 degrees from hanging down: past
    // that the thigh would have to go over from the front end of its range to the back.
    up = std::min(up, std::max(0., std::sqrt(3.)*ahead));
    // Nearer the hip than a folded knee brings it, the leg folds under the body: it is moved out to there, evenly, away
    // from a point above the hip.
    const double folded = std::sqrt(upper*upper+lower*lower+2*upper*lower*std::cos(KNEE_FLEXION));
    if (std::hypot(ahead, up) < folded) {
        const double above = .9*folded, fall = up-above, length = ahead*ahead+fall*fall;
        const double by = (std::sqrt(square(above*fall)+length*(folded*folded-above*above))-above*fall)/length;
        ahead *= by; up = above+by*fall;
    }
    // A leg that bears nothing never locks its knee straight.
    const double distance = std::max(1e-6, std::min(.995*(upper+lower), std::hypot(ahead, up)));
    const double towards = std::atan2(ahead, -up);      // from hanging down, forward positive
    const double inside = std::clamp((upper*upper+distance*distance-lower*lower)/(2*upper*distance), -1., 1.);
    const double thigh = std::clamp(towards+std::acos(inside), HIP_FLEXION[0], HIP_FLEXION[1]);
    // The knee bends for how near the foot is, wherever the hip lets it go.
    const double knee = std::min(KNEE_FLEXION, std::acos(std::clamp((distance*distance-upper*upper-lower*lower)/(2*upper*lower), -1., 1.)));
    auto bone = [&](double angle, double length) { return raised((length*c*std::sin(angle))*forward+(length*s)*out, -length*c*std::cos(angle)); };
    const V3 bent = hip+bone(thigh, upper);
    return {bent, bent+bone(thigh-knee, lower)};
}

Tilt ankle_tilt(V3 shin, V2 forward, Side side, double level)
{
    const double across = cross(forward, flat(shin)), way = sign(side);
    double pitch = -std::atan2(dot(flat(shin), forward), shin.z), roll = given(level) ? -std::asin(across/size(shin)) : -std::atan2(across, shin.z);
    pitch += std::clamp((given(level) ? level : 0.)-pitch, -ANKLE_PLANTARFLEXION, ANKLE_DORSIFLEXION);
    // Brockett and Chapman (2016): about 23 degrees inversion and 12 eversion.
    roll += way*std::clamp(-way*roll, -23*PI/180, 12*PI/180);
    return {std::clamp(pitch, -PI/2, PI/2), roll};
}
